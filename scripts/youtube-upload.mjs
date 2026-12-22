#!/usr/bin/env node
import { createReadStream, statSync } from "node:fs";
import { basename, resolve } from "node:path";

function arg(name, fallback = undefined) {
  const i = process.argv.indexOf(`--${name}`);
  return i >= 0 ? process.argv[i + 1] : fallback;
}

function required(name) {
  const value = arg(name);
  if (!value) throw new Error(`Missing --${name}`);
  return value;
}

async function main() {
  const file = resolve(required("file"));
  const title = required("title");
  const description = arg("description", "");
  const privacy = arg("privacy", "private");
  const categoryId = arg("category", "27");
  const tags = arg("tags", "").split(",").map(x => x.trim()).filter(Boolean);

  if (!["private", "unlisted"].includes(privacy)) {
    throw new Error("For safety, this uploader permits only private or unlisted uploads. Public publishing is intentionally disabled.");
  }
  if (title.length > 100) throw new Error("YouTube title must be 100 characters or fewer.");
  if (description.length > 5000) throw new Error("Description must be 5000 characters or fewer.");

  const clientId = process.env.GOOGLE_CLIENT_ID;
  const clientSecret = process.env.GOOGLE_CLIENT_SECRET;
  const refreshToken = process.env.GOOGLE_REFRESH_TOKEN;
  if (!clientId || !clientSecret || !refreshToken) {
    throw new Error("Missing Google OAuth credentials. Add GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET and GOOGLE_REFRESH_TOKEN as GitHub Actions repository secrets. Never commit them.");
  }

  const stat = statSync(file);
  if (!stat.isFile() || stat.size === 0) throw new Error("Video file is missing or empty.");
  const contentType = file.toLowerCase().endsWith(".mov") ? "video/quicktime" : "video/mp4";

  const tokenResponse = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      client_id: clientId,
      client_secret: clientSecret,
      refresh_token: refreshToken,
      grant_type: "refresh_token"
    })
  });
  const tokenBody = await tokenResponse.json();
  if (!tokenResponse.ok || !tokenBody.access_token) {
    throw new Error(`Google OAuth token refresh failed (${tokenResponse.status}): ${JSON.stringify(tokenBody)}`);
  }

  const metadata = {
    snippet: { title, description, categoryId, tags },
    status: { privacyStatus: privacy, selfDeclaredMadeForKids: false }
  };
  const initResponse = await fetch("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", {
    method: "POST",
    headers: {
      authorization: `Bearer ${tokenBody.access_token}`,
      "content-type": "application/json; charset=UTF-8",
      "x-upload-content-length": String(stat.size),
      "x-upload-content-type": contentType
    },
    body: JSON.stringify(metadata)
  });
  if (!initResponse.ok) {
    throw new Error(`YouTube upload session creation failed (${initResponse.status}): ${await initResponse.text()}`);
  }
  const uploadUrl = initResponse.headers.get("location");
  if (!uploadUrl) throw new Error("YouTube did not return a resumable upload URL.");

  const uploadResponse = await fetch(uploadUrl, {
    method: "PUT",
    headers: { "content-type": contentType, "content-length": String(stat.size) },
    body: createReadStream(file),
    duplex: "half"
  });
  const result = await uploadResponse.json();
  if (!uploadResponse.ok || !result.id) {
    throw new Error(`Video upload failed (${uploadResponse.status}): ${JSON.stringify(result)}`);
  }

  console.log(JSON.stringify({
    success: true,
    videoId: result.id,
    title: result.snippet?.title ?? title,
    privacyStatus: result.status?.privacyStatus ?? privacy,
    url: `https://www.youtube.com/watch?v=${result.id}`,
    sourceFile: basename(file)
  }, null, 2));
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
