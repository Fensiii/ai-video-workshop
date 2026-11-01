/* Minimal EGL stub: skia-python links these symbols but CPU raster surfaces never call them. */
#include <stddef.h>
void *eglGetCurrentDisplay(void) { return NULL; }
void *eglGetProcAddress(const char *name) { (void)name; return NULL; }
const char *eglQueryString(void *dpy, int name) { (void)dpy; (void)name; return NULL; }
