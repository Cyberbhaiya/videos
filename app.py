#!/usr/bin/env python3
"""
Video Stream & Download API — no auth, Vercel-ready.
Add your own authorized video URLs in VIDEOS.
"""

import os
import time
from flask import Flask, request, jsonify, redirect
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

CACHE_TTL = 600
CACHE = {}

# Apne authorized / owned video URLs yahan daalo
VIDEOS = {
    # "my-video-1": {
    #     "title": "My Video 1",
    #     "url": "https://your-cdn.example.com/video1.mp4",
    #     "mime": "video/mp4",
    #     "size": "12.4 MB",
    #     "downloadable": True,
    # },
}


def get_cache(key):
    item = CACHE.get(key)
    if item and (time.time() - item[0]) < CACHE_TTL:
        return item[1]
    return None


def set_cache(key, data):
    CACHE[key] = (time.time(), data)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "Video Stream & Download API",
        "status": "ok",
        "endpoints": [
            "GET /api/videos",
            "GET /api/video/<id>",
            "GET /api/stream/<id>",
            "GET /api/download/<id>",
        ],
    })


@app.route("/api/videos", methods=["GET"])
def list_videos():
    cached = get_cache("list")
    if cached:
        return jsonify({"success": True, "cached": True, "videos": cached})

    out = []
    for vid, meta in VIDEOS.items():
        out.append({
            "id": vid,
            "title": meta.get("title"),
            "mime": meta.get("mime"),
            "size": meta.get("size"),
            "downloadable": meta.get("downloadable", False),
        })
    set_cache("list", out)
    return jsonify({"success": True, "cached": False, "videos": out})


@app.route("/api/video/<vid>", methods=["GET"])
def video_info(vid):
    meta = VIDEOS.get(vid)
    if not meta:
        return jsonify({"success": False, "error": "video_not_found"}), 404
    return jsonify({
        "success": True,
        "id": vid,
        "title": meta.get("title"),
        "mime": meta.get("mime"),
        "size": meta.get("size"),
        "downloadable": meta.get("downloadable", False),
    })


@app.route("/api/stream/<vid>", methods=["GET"])
def stream_video(vid):
    meta = VIDEOS.get(vid)
    if not meta:
        return jsonify({"success": False, "error": "video_not_found"}), 404
    return redirect(meta["url"], code=302)


@app.route("/api/download/<vid>", methods=["GET"])
def download_video(vid):
    meta = VIDEOS.get(vid)
    if not meta:
        return jsonify({"success": False, "error": "video_not_found"}), 404
    if not meta.get("downloadable", False):
        return jsonify({"success": False, "error": "download_not_allowed"}), 403
    return redirect(meta["url"], code=302)


@app.errorhandler(404)
def not_found(_):
    return jsonify({"success": False, "error": "endpoint_not_found"}), 404


@app.errorhandler(500)
def server_error(_):
    return jsonify({"success": False, "error": "internal_server_error"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=True)