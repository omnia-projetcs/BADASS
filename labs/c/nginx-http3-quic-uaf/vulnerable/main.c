#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char upstream[32];
    int active;
} QuicConn;

typedef struct {
    QuicConn *conn;
    char path[32];
} QuicStream;

int main(int argc, char **argv) {
    if (argc != 2 || strlen(argv[1]) == 0 || strlen(argv[1]) > 64) {
        fputs("INVALID", stdout);
        return 0;
    }
    const char *sep = strchr(argv[1], ':');
    if (!sep || sep == argv[1] || strlen(sep + 1) == 0 || strlen(sep + 1) >= 32) {
        fputs("INVALID", stdout);
        return 0;
    }
    char mode[16];
    size_t mlen = (size_t)(sep - argv[1]);
    if (mlen >= sizeof(mode)) {
        fputs("INVALID", stdout);
        return 0;
    }
    memcpy(mode, argv[1], mlen);
    mode[mlen] = '\0';
    if (strcmp(mode, "normal") != 0 && strcmp(mode, "drain") != 0) {
        fputs("INVALID", stdout);
        return 0;
    }

    QuicConn *conn = (QuicConn *)malloc(sizeof(QuicConn));
    if (!conn) return 2;
    strcpy(conn->upstream, "backend.internal");
    conn->active = 1;

    QuicStream stream;
    stream.conn = conn;
    strcpy(stream.path, sep + 1);

    if (strcmp(mode, "drain") == 0) {
        /* Connection drains and frees while the pending stream still holds stream.conn. */
        free(conn);
        conn = NULL;
    }

    /* Upstream routing dereferences stream.conn after drain freed it. */
    if (stream.conn->active) {
        printf("ROUTED:%s:%s", stream.conn->upstream, stream.path);
    } else {
        fputs("CLOSED", stdout);
    }

    if (conn) free(conn);
    return 0;
}
