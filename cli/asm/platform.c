#include "platform.h"

#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    PathChar *path;
    Word handle;
} Stage;

typedef struct {
    PathChar *native;
    char *path;
    char *key;
} Home;

Word lj_main(Word argc, Word argv);
Word lj_clock(void);

Word lj_timing(Word command, Word status, Word started) {
    Word now = lj_clock();
    Word duration = now >= started ? now - started : 0;
    const char *unit = "us";
    if (duration >= 1000000000) {
        duration /= 1000000;
        unit = "s";
    } else if (duration >= 1000000) {
        duration /= 1000;
        unit = "ms";
    }
    fprintf(stderr, "[time] command=%s status=%s elapsed=%" PRIu64 ".%03" PRIu64 "%s\n",
            (const char *)command, status ? "error" : "ok", duration / 1000, duration % 1000, unit);
    return 0;
}

Word lj_new_stage(Word destination) {
    PathChar *target = native_path((const char *)destination);
    if (!target)
        return 0;
    PathChar *parent = path_missing(target) ? output_parent(target) : NULL;
    free(target);
    if (!parent)
        return 0;
    PathChar *path = join_path(parent, PATH_TEXT(".lightjunction-XXXXXXXXXXXXXXXX"));
    free(parent);
    Stage *stage = malloc(sizeof(*stage));
    if (!stage || !path || new_temp(path, 0, &stage->handle)) {
        free(path);
        free(stage);
        return 0;
    }
    stage->path = path;
    return (Word)stage;
}

Word lj_stage_handle(Word address) {
    return ((const Stage *)address)->handle;
}

Word lj_publish_stage(Word address, Word destination) {
    Stage *stage = (Stage *)address;
    int failed = sync_close(stage->handle);
    stage->handle = UINT64_MAX;
    if (failed)
        return 1;
    PathChar *target = native_path((const char *)destination);
    failed = !target || publish_file(stage->path, target);
    free(target);
    return (Word)failed;
}

Word lj_drop_stage(Word address) {
    Stage *stage = (Stage *)address;
    if (stage) {
        if (stage->handle != UINT64_MAX)
            close_file(stage->handle);
        remove_file(stage->path);
        free(stage->path);
        free(stage);
    }
    return 0;
}

Word lj_drop_home(Word address) {
    Home *home = (Home *)address;
    if (home) {
        remove_tree(home->native);
        free(home->native);
        free(home->path);
        free(home->key);
        free(home);
    }
    return 0;
}

Word lj_new_home(Word key, Word size) {
    PathChar *base = temporary_base();
    if (!base)
        return 0;
    PathChar *path = join_path(base, PATH_TEXT(".lightjunction-XXXXXXXXXXXXXXXX"));
    free(base);
    Home *home = calloc(1, sizeof(*home));
    if (!home || !path || new_temp(path, 1, NULL)) {
        free(path);
        free(home);
        return 0;
    }
    home->native = path;
    PathChar *key_path = join_path(path, PATH_TEXT("recipient.asc"));
    home->path = utf8_path(path);
    home->key = key_path ? utf8_path(key_path) : NULL;
    int failed = !home->path || !home->key ||
                 write_key(key_path, (const void *)key, (size_t)size) || set_gpg_home(path);
    free(key_path);
    if (failed) {
        lj_drop_home((Word)home);
        return 0;
    }
    return (Word)home;
}

Word lj_home_path(Word address) {
    return (Word)((const Home *)address)->path;
}

Word lj_key_path(Word address) {
    return (Word)((const Home *)address)->key;
}
