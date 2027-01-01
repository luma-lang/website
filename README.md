# Luma website

This repository builds [luma-lang.org](https://luma-lang.org/). The pages,
styles, scripts and fonts live in [public/](public/). The language reference
comes from a pinned checkout of the [Luma compiler](https://github.com/luma-lang/luma).

## Local preview

You need Git, Make and Python 3.9 or later.

```sh
git clone --recurse-submodules https://github.com/luma-lang/website.git
cd website
make serve
```

Open [127.0.0.1:8000](http://127.0.0.1:8000/). Run `make check` to rebuild
`build/site/` and check links offline without starting the server.

## Contributing

Edit the pages in `public/` and the shared navigation in `header.html`.
The build inlines `theme.js` before loading styles so a saved theme applies
on the first paint. Run `make check` before opening a pull request.
After pulling a change to the compiler revision, run `git submodule update --init`.

For reference changes, edit [docs/ai in the compiler repository](https://github.com/luma-lang/luma/tree/main/docs/ai).
Preview a sibling checkout with `make serve LUMA_DIR=../luma`. To include a
merged change, fetch and check out its commit in the `luma` submodule, run
`make check` and commit the updated submodule pointer.

Each push to this repository's `main` branch publishes the checked site to
[luma-lang.org](https://luma-lang.org/) through GitHub Actions. Pull requests
run checks only. See the [deployment guide](DEPLOYMENT.md) for details.

## License

The site is [MIT licensed](LICENSE). The bundled IBM Plex fonts use the
[SIL Open Font License](public/assets/fonts/OFL.txt). The build copies the
license for the pinned language reference into `ai/LICENSE.txt`. See
[the compiler's notices](https://github.com/luma-lang/luma/blob/main/NOTICE)
for the compiler, standard library and runtime.
