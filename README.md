# ddimension Kodi Repository

Kodi addon repository for Kodi 22 (Piers), served from GitHub Pages:

- Install: download <https://ddimension.github.io/kodi-repo/repository.ddimension.zip> and use
  Add-ons -> Install from zip file. Then install pvr.hts / inputstream.whep from the repository.
- Index: <https://ddimension.github.io/kodi-repo/piers/addons.xml>

The workflow `publish.yml` downloads the latest GitHub Releases of `ddimension/pvr.hts` and
`ddimension/inputstream.whep`, generates `piers/addons.xml`, `addons.xml.md5` and `piers/<id>/<id>-<version>.zip`
and deploys it. It runs hourly, on manual dispatch and on `repository_dispatch` (event `addon-released`).
