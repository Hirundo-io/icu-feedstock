/* Checks the ICU-23572 backport: a cloned x11-compound-text converter keeps
 * working after its original is closed, and ucnv_setSubstString() does not
 * free the converter's private data. Run under valgrind so that a use after
 * free fails the check even when it happens not to crash. */
#include <stdio.h>
#include <string.h>
#include <unicode/ucnv.h>

static int failed(const char *what, UErrorCode err) {
    fprintf(stderr, "FAIL: %s: %s\n", what, u_errorName(err));
    return 1;
}

int main(void) {
    static const UChar thai[] = {0x0e01, 0x0e02};
    static const UChar sub[] = {0x5a, 0x5a, 0x5a};
    static const UChar lone_surrogate[] = {0xd900};
    char expected[16], actual[16];
    UErrorCode err = U_ZERO_ERROR;

    UConverter *cnv = ucnv_open("x11-compound-text", &err);
    if (U_FAILURE(err)) return failed("ucnv_open", err);
    UConverter *clone = ucnv_clone(cnv, &err);
    if (U_FAILURE(err)) return failed("ucnv_clone", err);
    int32_t expected_length = ucnv_fromUChars(cnv, expected, sizeof expected, thai, 2, &err);
    ucnv_close(cnv);
    ucnv_flushCache();
    int32_t actual_length = ucnv_fromUChars(clone, actual, sizeof actual, thai, 2, &err);
    ucnv_close(clone);
    if (U_FAILURE(err)) return failed("convert with the clone", err);
    if (actual_length != expected_length || memcmp(actual, expected, actual_length) != 0) {
        fprintf(stderr, "FAIL: the clone converts differently from the original\n");
        return 1;
    }

    cnv = ucnv_open("x11-compound-text", &err);
    ucnv_setSubstString(cnv, sub, 3, &err);
    if (U_FAILURE(err)) return failed("ucnv_setSubstString", err);
    actual_length = ucnv_fromUChars(cnv, actual, sizeof actual, lone_surrogate, 1, &err);
    ucnv_close(cnv);
    if (U_FAILURE(err) || actual_length != 3 || memcmp(actual, "ZZZ", 3) != 0)
        return failed("convert with the substitution string", err);

    puts("x11-compound-text clone checks passed");
    return 0;
}
