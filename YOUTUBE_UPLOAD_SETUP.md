# GeoVerse YouTube upload setup

This repository can produce the video and publishing package. The uploader below sends a finished MP4 to the YouTube channel using the YouTube Data API v3.

## Safety defaults

- Upload privacy is restricted to `private` or `unlisted`; public publishing is deliberately disabled in this script.
- Review the final MP4, title, description, thumbnail and rights before uploading.
- The script does not store credentials in the repository. Keep OAuth credentials in your local environment or a secret manager.
- A successful API response means the video was uploaded; processing and HD availability may take additional time.

## One-time Google setup

1. Open Google Cloud Console and create or select a project.
2. Enable **YouTube Data API v3** for that project.
3. Configure the OAuth consent screen for your Google account and add your account as a test user if the app is in testing.
4. Create an OAuth client ID. A Desktop app client is suitable for a local workflow.
5. Use Google's OAuth 2.0 authorization flow with this scope:
   `https://www.googleapis.com/auth/youtube.upload`
   Request offline access and retain the refresh token securely. The Google account used in this consent flow must own or manage the GeoVerse YouTube channel.
6. Keep the OAuth client ID, client secret and refresh token private. Never paste them into a chat, commit them, or put them in a public file.

Google may require additional OAuth consent-screen configuration or verification depending on the account and app status. The API project is subject to YouTube API quota.

## Set local environment variables

Set these three values in the terminal session where you run the uploader:

**macOS / Linux**
```sh
export GOOGLE_CLIENT_ID="your-client-id"
export GOOGLE_CLIENT_SECRET="your-client-secret"
export GOOGLE_REFRESH_TOKEN="your-refresh-token"
```

**Windows PowerShell**
```powershell
$env:GOOGLE_CLIENT_ID="your-client-id"
$env:GOOGLE_CLIENT_SECRET="your-client-secret"
$env:GOOGLE_REFRESH_TOKEN="your-refresh-token"
```

Do not replace placeholders in a tracked file. Use your own secure local secret store where possible.

## Upload a reviewed video

From the repository root, with Node.js 24+:

**Private test upload (recommended first)**
```sh
node scripts/youtube-upload.mjs --file "./path/to/GeoVerse-video.mp4" --title "Your reviewed title" --description "Your reviewed description" --privacy private --category 27 --tags "geography,GIS,maps"
```

**Unlisted upload**
```sh
node scripts/youtube-upload.mjs --file "./path/to/GeoVerse-video.mp4" --title "Your reviewed title" --description "Your reviewed description" --privacy unlisted --category 27 --tags "geography,GIS,maps"
```

The script prints the video ID and URL after YouTube accepts the upload. It uses resumable upload and does not publish publicly.

## GeoVerse production flow

1. Create an English episode in the Studio or CLI (Shorts: vertical 9:16; long-form: horizontal 16:9).
2. Review and approve the research, script, narration, visuals and preview.
3. Render the MP4 and inspect it with the project's media audit.
4. Prepare and review the generated `.youtube.txt` metadata and thumbnail.
5. Run the uploader with `--privacy private` for the first test.
6. Verify the upload in YouTube Studio before changing any privacy setting manually.

## Current limitation

The repository's production pipeline does not yet automatically authenticate to YouTube or upload after rendering. This uploader is a separate, explicit local step. Google OAuth credentials and a first private test upload are still required before the channel connection can be considered verified. No public upload is performed automatically.
