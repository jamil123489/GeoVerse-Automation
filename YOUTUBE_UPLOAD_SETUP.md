# GeoVerse YouTube upload setup

GeoVerse uses GitHub Actions for the upload workflow. No paid HeyGen account or other paid video service is required for this GitHub-based upload step.

## Safety defaults

- The GitHub Actions uploader always uploads as **private**.
- Public publishing is not enabled by this workflow.
- Review the final MP4, title, description, thumbnail and rights before starting the upload.
- Never commit OAuth credentials or paste them into chat.
- A successful API response means YouTube accepted the upload; processing and HD availability may take additional time.

## One-time Google setup

1. Open Google Cloud Console and create or select a project.
2. Enable **YouTube Data API v3**.
3. Configure the OAuth consent screen for your Google account. If the app is in testing, add the channel-owning Google account as a test user.
4. Create an OAuth client ID and obtain an offline refresh token using this scope:
   `https://www.googleapis.com/auth/youtube.upload`
5. The Google account used in OAuth must own or manage the GeoVerse YouTube channel.
6. Keep the client ID, client secret and refresh token private.

Google may require additional OAuth consent-screen configuration or verification depending on the account and app status. The API project is subject to YouTube API quota.

## Add credentials to GitHub Secrets

In the repository, open **Settings → Secrets and variables → Actions → New repository secret**. Add these three secrets separately:

- `GOOGLE_CLIENT_ID`
- `GOOGLE_CLIENT_SECRET`
- `GOOGLE_REFRESH_TOKEN`

Paste each value directly into its matching GitHub Secret field. Do not put credentials in workflow inputs, source files, commits, issues or chat messages.

## Run a private upload from GitHub

1. Open the repository's **Actions** tab.
2. Select **GeoVerse YouTube private upload**.
3. Select **Run workflow**.
4. Enter the source successful CI run ID and its media artifact name.
5. Enter the exact MP4 path inside that artifact, plus the reviewed title, description and tags.
6. Start the workflow. It downloads the selected artifact and uploads the video with privacy fixed to **private**.
7. Check the workflow result and then verify the video in YouTube Studio.

The workflow requires the three repository secrets above. It cannot upload until Google OAuth is configured.

## Current media-generation limitation

The current CI media artifact is an offline synthetic demo used to test rendering and export. It is not automatically a finished, researched GeoVerse episode. Do not upload that test artifact as a real channel episode. A real episode still needs its research, script, narration, visuals, final review and render before upload.

## Repository uploader

The standalone uploader is in `scripts/youtube-upload.mjs`. The GitHub Actions workflow calls it with `--privacy private`; the workflow does not offer a public publishing option.
