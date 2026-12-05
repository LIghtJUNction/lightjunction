#include "platform.h"

#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

Word lj_main(Word argc, Word argv);

int main(int argc, char **argv) {
    struct sigaction ignore = {0};
    ignore.sa_handler = SIG_IGN;
    sigemptyset(&ignore.sa_mask);
    if (sigaction(SIGPIPE, &ignore, NULL))
        return 1;
    return (int)lj_main((Word)argc, (Word)argv);
}

Word lj_clock(void) {
    struct timespec value;
    if (clock_gettime(CLOCK_MONOTONIC, &value))
        return 0;
    return (Word)value.tv_sec * 1000000000 + (Word)value.tv_nsec;
}

Word lj_is_terminal(Word stream) {
    return isatty((int)stream) != 0;
}

Word lj_stream_error(void) {
    if (errno == EINTR)
        return 2;
    return errno != EPIPE;
}

Word lj_console_write(Word handle, Word text, Word bytes) {
    (void)handle;
    (void)text;
    (void)bytes;
    return (Word)-2;
}

char *utf8_path(const char *path) {
    return strdup(path);
}

char *native_path(const char *path) {
    return strdup(path);
}

char *join_path(const char *parent, const char *leaf) {
    size_t length = strlen(parent);
    size_t leaf_bytes = strlen(leaf) + 1;
    char *path = malloc(length + leaf_bytes + 1);
    if (!path)
        return NULL;
    memcpy(path, parent, length);
    if (length && path[length - 1] != '/')
        path[length++] = '/';
    memcpy(path + length, leaf, leaf_bytes);
    return path;
}

char *temporary_base(void) {
    const char *base = getenv("TMPDIR");
    return realpath(base && *base ? base : "/tmp", NULL);
}

char *output_parent(const char *path) {
    const char *slash = strrchr(path, '/');
    if (!slash)
        return strdup(".");
    return strndup(path, slash == path ? 1 : (size_t)(slash - path));
}

int path_missing(const char *path) {
    struct stat info;
    return lstat(path, &info) < 0 && errno == ENOENT;
}

int new_temp(char *pattern, int directory, Word *handle) {
    if (directory)
        return !mkdtemp(pattern);
    int fd = mkstemp(pattern);
    if (fd < 0)
        return -1;
    if (fcntl(fd, F_SETFD, FD_CLOEXEC) < 0) {
        close(fd);
        unlink(pattern);
        return -1;
    }
    *handle = (Word)fd;
    return 0;
}

int write_key(const char *path, const void *key, size_t size) {
    int fd = open(path, O_WRONLY | O_CREAT | O_EXCL | O_CLOEXEC, 0600);
    if (fd < 0)
        return -1;
    const char *bytes = key;
    while (size) {
        ssize_t written = write(fd, bytes, size);
        if (written < 0 && errno == EINTR)
            continue;
        if (written <= 0) {
            close(fd);
            return -1;
        }
        bytes += written;
        size -= (size_t)written;
    }
    return close(fd);
}

int set_gpg_home(const char *path) {
    return setenv("GNUPGHOME", path, 1);
}

int sync_close(Word handle) {
    int success;
    do {
        success = fsync((int)handle);
    } while (success < 0 && errno == EINTR);
    int closed = close((int)handle);
    return success || closed;
}

void close_file(Word handle) {
    close((int)handle);
}

int publish_file(const char *staged, const char *output) {
    return link(staged, output);
}

void remove_file(const char *path) {
    unlink(path);
}

void remove_tree(const char *path) {
    DIR *directory = opendir(path);
    if (!directory)
        return;
    for (struct dirent *entry; (entry = readdir(directory));) {
        if (!strcmp(entry->d_name, ".") || !strcmp(entry->d_name, ".."))
            continue;
        char *child = join_path(path, entry->d_name);
        if (!child)
            continue;
        struct stat info;
        if (!lstat(child, &info) && S_ISDIR(info.st_mode))
            remove_tree(child);
        else
            unlink(child);
        free(child);
    }
    closedir(directory);
    rmdir(path);
}

Word lj_find_tool(Word address) {
    const char *name = (const char *)address;
    const char *path = getenv("PATH");
    if (!path)
        return 0;
    do {
        const char *end = strchr(path, ':');
        size_t size = end ? (size_t)(end - path) : strlen(path);
        char *dir = size ? strndup(path, size) : strdup(".");
        char *candidate = dir ? join_path(dir, name) : NULL;
        free(dir);
        if (!candidate)
            return 0;
        struct stat info;
        if (access(candidate, X_OK) == 0 && stat(candidate, &info) == 0 && S_ISREG(info.st_mode))
            return (Word)candidate;
        free(candidate);
        path = end ? end + 1 : NULL;
    } while (path);
    return 0;
}
