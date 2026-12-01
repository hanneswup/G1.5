# G1.5 Validator cloud package

Prepared for a single Railway service with a persistent volume.
No cloud project has been created by these files alone.

1. Build the allowlisted package with `python deploy/package.py` (output: `dist/G1_5_Validator_Cloud_Package.zip`).
   It includes runtime code, selected processed reference data, all blank
   templates, the supplied standard BOM, and historical demo PDFs referenced
   by the prototype. It contains company data: use a private project/repository.
   Existing `data/uploads`, tests and unrelated source documents are excluded.
2. Connect the deployment account, upload/push the extracted package to a
   private deployment source and select its root `railway.toml`.
3. Use an EU region if appropriate for the project and attach a persistent
   volume at `/persistent`. Set one replica. Set `G15_UPLOAD_DIR=/persistent/uploads`.
4. Set `G15_PASSWORD_SHA256` as a secret: the lowercase SHA-256 digest of a
   long, randomly generated access password. Do not put the password or its
   digest in source control. Configure it before starting the deployment.
5. Railway supplies `PORT`; `deploy/start.py` binds to `0.0.0.0` on that port.
   Enable the HTTPS service domain, verify the login screen and test the app.
6. Share the URL and access password separately. Password changes invalidate
   sessions on their next rerun. Users share the same access password; this is
   prototype access control, not SSO, user roles or a production audit system.
7. Back up the volume using the hosting account's backup policy. Session-only
   rule edits still require CSV download; the deployment does not change this.

Local container test (Docker required):

```text
docker build -f deploy/Dockerfile -t g15-validator .
docker run --rm -p 8501:8501 --env-file private.env -v g15-uploads:/persistent g15-validator
```

Run these commands from the extracted package root. `private.env` must contain
the secret environment variable and must never be included in the package.
The default local Streamlit startup remains available without this cloud gate.
