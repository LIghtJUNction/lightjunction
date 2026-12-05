#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <bcrypt.h>

#include "platform.h"

#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

Word lj_main(Word argc, Word argv);

char *utf8_path(const wchar_t *path) {
    int length = WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, path, -1, NULL, 0, NULL, NULL);
    char *bytes = length ? malloc((size_t)length) : NULL;
    if (bytes && !WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, path, -1, bytes, length, NULL, NULL)) {
        free(bytes);
        return NULL;
    }
    return bytes;
}

wchar_t *native_path(const char *path) {
    int length = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, path, -1, NULL, 0);
    wchar_t *wide = length ? malloc((size_t)length * sizeof(*wide)) : NULL;
    if (wide && !MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, path, -1, wide, length)) {
        free(wide);
        return NULL;
    }
    return wide;
}

int wmain(int argc, wchar_t **argv) {
    char **bytes = calloc((size_t)argc + 1, sizeof(*bytes));
    if (!bytes)
        return 1;
    int result = 2;
    for (int i = 0; i < argc; ++i) {
        bytes[i] = utf8_path(argv[i]);
        if (!bytes[i]) {
            fputs("error: Arguments must be valid Unicode\n", stderr);
            goto cleanup;
        }
    }
    result = (int)lj_main((Word)argc, (Word)bytes);
cleanup:
    for (int i = 0; i < argc; ++i)
        free(bytes[i]);
    free(bytes);
    return result;
}

Word lj_clock(void) {
    LARGE_INTEGER ticks, frequency;
    if (!QueryPerformanceCounter(&ticks) || !QueryPerformanceFrequency(&frequency))
        return 0;
    Word cycle = (Word)ticks.QuadPart;
    Word rate = (Word)frequency.QuadPart;
    return (cycle / rate) * 1000000000 + (cycle % rate) * 1000000000 / rate;
}

Word lj_is_terminal(Word stream) {
    DWORD mode;
    return GetConsoleMode(GetStdHandle(stream == 0 ? STD_INPUT_HANDLE : STD_OUTPUT_HANDLE), &mode) != 0;
}

Word lj_stream_error(void) {
    DWORD error = GetLastError();
    return error != ERROR_BROKEN_PIPE && error != ERROR_NO_DATA;
}

Word lj_console_write(Word handle, Word text, Word bytes) {
    HANDLE output = (HANDLE)handle;
    DWORD mode;
    if (!GetConsoleMode(output, &mode))
        return (Word)-2;
    if (!bytes)
        return 0;
    if (bytes > INT_MAX)
        return 1;
    const char *utf8 = (const char *)text;
    int count = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, utf8, (int)bytes, NULL, 0);
    wchar_t *wide = count > 0 ? malloc((size_t)count * sizeof(*wide)) : NULL;
    if (!wide)
        return 1;
    int converted = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, utf8, (int)bytes, wide, count);
    int offset = 0;
    while (offset < converted) {
        DWORD written = 0;
        if (!WriteConsoleW(output, wide + offset, (DWORD)(converted - offset), &written, NULL) || !written)
            break;
        offset += (int)written;
    }
    free(wide);
    return converted != count || offset != count;
}

wchar_t *join_path(const wchar_t *parent, const wchar_t *leaf) {
    size_t size = wcslen(parent);
    size_t leaf_chars = wcslen(leaf) + 1;
    wchar_t *path = malloc((size + leaf_chars + 1) * sizeof(*path));
    if (!path)
        return NULL;
    memcpy(path, parent, size * sizeof(*path));
    if (size && path[size - 1] != L'\\' && path[size - 1] != L'/')
        path[size++] = L'\\';
    memcpy(path + size, leaf, leaf_chars * sizeof(*path));
    return path;
}

static wchar_t *full_path(const wchar_t *path, wchar_t **leaf) {
    DWORD size = GetFullPathNameW(path, 0, NULL, NULL);
    wchar_t *absolute = size ? malloc(size * sizeof(*absolute)) : NULL;
    if (!absolute)
        return NULL;
    DWORD used = GetFullPathNameW(path, size, absolute, leaf);
    if (!used || used >= size) {
        free(absolute);
        return NULL;
    }
    return absolute;
}

wchar_t *temporary_base(void) {
    wchar_t temporary[32768];
    DWORD used = GetTempPathW(sizeof(temporary) / sizeof(*temporary), temporary);
    if (!used || used >= sizeof(temporary) / sizeof(*temporary))
        return NULL;
    return full_path(temporary, NULL);
}

wchar_t *output_parent(const wchar_t *path) {
    wchar_t *leaf = NULL;
    wchar_t *absolute = full_path(path, &leaf);
    if (!absolute || !leaf || !*leaf) {
        free(absolute);
        return NULL;
    }
    *leaf = L'\0';
    return absolute;
}

int path_missing(const wchar_t *path) {
    DWORD attributes = GetFileAttributesW(path);
    if (attributes != INVALID_FILE_ATTRIBUTES)
        return 0;
    DWORD reason = GetLastError();
    return reason == ERROR_FILE_NOT_FOUND || reason == ERROR_PATH_NOT_FOUND;
}

int new_temp(wchar_t *pattern, int directory, Word *handle) {
    static const wchar_t digits[] = L"0123456789abcdef";
    wchar_t *suffix = pattern + wcslen(pattern) - 16;
    for (int attempt = 0; attempt < 64; ++attempt) {
        unsigned char random[8];
        if (BCryptGenRandom(NULL, random, sizeof(random), BCRYPT_USE_SYSTEM_PREFERRED_RNG) != 0)
            return -1;
        for (int i = 0; i < 8; ++i) {
            suffix[2*i] = digits[random[i] >> 4];
            suffix[2*i + 1] = digits[random[i] & 15];
        }
        if (directory) {
            if (CreateDirectoryW(pattern, NULL))
                return 0;
        } else {
            HANDLE file = CreateFileW(pattern, GENERIC_WRITE, FILE_SHARE_READ, NULL, CREATE_NEW,
                                      FILE_ATTRIBUTE_NORMAL, NULL);
            if (file != INVALID_HANDLE_VALUE) {
                *handle = (Word)file;
                return 0;
            }
        }
        DWORD reason = GetLastError();
        if (reason != ERROR_ALREADY_EXISTS && reason != ERROR_FILE_EXISTS)
            return -1;
    }
    return -1;
}

int write_key(const wchar_t *path, const void *key, size_t size) {
    HANDLE file = CreateFileW(path, GENERIC_WRITE, 0, NULL, CREATE_NEW, FILE_ATTRIBUTE_NORMAL, NULL);
    if (file == INVALID_HANDLE_VALUE)
        return -1;
    DWORD written = 0;
    BOOL success = size <= MAXDWORD && WriteFile(file, key, (DWORD)size, &written, NULL);
    BOOL closed = CloseHandle(file);
    return !success || !closed || written != size;
}

int set_gpg_home(const wchar_t *path) {
    return !SetEnvironmentVariableW(L"GNUPGHOME", path);
}

int sync_close(Word handle) {
    BOOL success = FlushFileBuffers((HANDLE)handle);
    BOOL closed = CloseHandle((HANDLE)handle);
    return !success || !closed;
}

void close_file(Word handle) {
    CloseHandle((HANDLE)handle);
}

int publish_file(const wchar_t *staged, const wchar_t *output) {
    return !CreateHardLinkW(output, staged, NULL);
}

void remove_file(const wchar_t *path) {
    DeleteFileW(path);
}

void remove_tree(const wchar_t *path) {
    wchar_t *pattern = join_path(path, L"*");
    if (!pattern)
        return;
    WIN32_FIND_DATAW entry;
    HANDLE entries = FindFirstFileW(pattern, &entry);
    free(pattern);
    if (entries != INVALID_HANDLE_VALUE) {
        do {
            if (!wcscmp(entry.cFileName, L".") || !wcscmp(entry.cFileName, L".."))
                continue;
            wchar_t *child = join_path(path, entry.cFileName);
            if (!child)
                continue;
            if (!(entry.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY))
                DeleteFileW(child);
            else if (entry.dwFileAttributes & FILE_ATTRIBUTE_REPARSE_POINT)
                RemoveDirectoryW(child);
            else
                remove_tree(child);
            free(child);
        } while (FindNextFileW(entries, &entry));
        FindClose(entries);
    }
    RemoveDirectoryW(path);
}

Word lj_find_tool(Word address) {
    const char *name = (const char *)address;
    const wchar_t *filename = strcmp(name, "age") ? L"gpg.exe" : L"age.exe";
    DWORD size = GetEnvironmentVariableW(L"PATH", NULL, 0);
    wchar_t *path = size ? malloc(size * sizeof(*path)) : NULL;
    if (!path)
        return 0;
    DWORD used = GetEnvironmentVariableW(L"PATH", path, size);
    if (!used || used >= size) {
        free(path);
        return 0;
    }
    char *result = NULL;
    for (wchar_t *dir = path; dir;) {
        wchar_t *end = wcschr(dir, L';');
        if (end)
            *end = L'\0';
        size_t length = wcslen(dir);
        if (length > 1 && *dir == L'"' && dir[length - 1] == L'"') {
            dir[length - 1] = L'\0';
            ++dir;
        }
        wchar_t *candidate = *dir ? join_path(dir, filename) : NULL;
        if (candidate) {
            DWORD flags = GetFileAttributesW(candidate);
            if (flags != INVALID_FILE_ATTRIBUTES && !(flags & FILE_ATTRIBUTE_DIRECTORY)) {
                wchar_t *absolute = full_path(candidate, NULL);
                if (absolute)
                    result = utf8_path(absolute);
                free(absolute);
            }
            free(candidate);
        }
        if (result)
            break;
        dir = end ? end + 1 : NULL;
    }
    free(path);
    return (Word)result;
}
