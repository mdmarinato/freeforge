**[Download freeforge 1.0.6](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/freeforge-1.0.6.zip)** · [Install and verify](https://github.com/mdmarinato/freeforge/blob/main/guides/install.md) · [Publish a site](https://github.com/mdmarinato/freeforge/blob/main/guides/publish.md) · [Build and test](https://github.com/mdmarinato/freeforge/blob/main/guides/build.md)

1. Extract the package and run `python3 freeforge.py` or `py freeforge.py` on Windows. Choose English or Brazilian Portuguese.
2. Run `npm run preview` to rebuild the developer guide before serving it locally.
3. Check the public guide, Worker and Oracle tunnel with `python3 scripts/check_live.py`. The hosted monitor runs on a 15-minute schedule.
4. The hosted Worker supports the Circuit2DSP domain and preserves potentiometer settings during analysis and export. Existing deployments need no changes to use the local CLI.

The release checks cover rendering, project creation, Worker routes and package integrity on Linux. Windows and macOS package verification remains on the roadmap.

[Tar archive](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/freeforge-1.0.6.tar.gz) · [SHA-256 checksums](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/SHA256SUMS.txt) · [Changelog](https://github.com/mdmarinato/freeforge/blob/main/CHANGELOG.md)
