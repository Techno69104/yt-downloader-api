from fastapi import FastAPI, Query
from fastapi.responses import RedirectResponse
import yt_dlp
import os

app = FastAPI()

# Configure yt-dlp options
YDL_OPTS = {
    'quiet': True,
    'no_warnings': True,
    'extract_flat': False,
}

@app.get("/")
def root():
    return {"message": "YouTube Downloader API is running", "endpoints": ["/info", "/download"]}

@app.get("/info")
def get_info(url: str = Query(...)):
    """Get video information without downloading"""
    try:
        with yt_dlp.YoutubeDL(YDL_OPTS) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                "title": info.get("title"),
                "duration": info.get("duration"),
                "uploader": info.get("uploader"),
                "thumbnail": info.get("thumbnail"),
                "success": True
            }
    except Exception as e:
        return {"error": str(e), "success": False}

@app.get("/download")
def download_video(url: str = Query(...)):
    """Get direct download URL for a video"""
    try:
        with yt_dlp.YoutubeDL(YDL_OPTS) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Find the best video format with audio
            # Look for format that has both video and audio
            if 'formats' in info:
                # First, try to find a format with both video and audio (non-adaptive)
                for f in info['formats']:
                    if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                        if f.get('height') and f.get('height') >= 720:
                            return {"success": True, "download_url": f['url']}
                
                # If no high quality combined format, get highest quality video + highest quality audio separately
                # Return the video URL (browser will handle it)
                best_video = None
                best_height = 0
                for f in info['formats']:
                    if f.get('vcodec') != 'none' and f.get('height'):
                        if f['height'] > best_height:
                            best_height = f['height']
                            best_video = f
                
                if best_video:
                    return {"success": True, "download_url": best_video['url']}
            
            return {"success": False, "error": "No download URL found"}
            
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/download/best")
def download_best(url: str = Query(...)):
    """Redirect to the best quality video URL"""
    import requests
    try:
        with yt_dlp.YoutubeDL(YDL_OPTS) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Get best quality combined format
            for f in info.get('formats', []):
                if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                    if f.get('height') and f.get('height') >= 720:
                        return RedirectResponse(f['url'])
            
            # Fallback to any video format
            for f in info.get('formats', []):
                if f.get('vcodec') != 'none' and f.get('url'):
                    return RedirectResponse(f['url'])
            
            return {"error": "No video found"}
    except Exception as e:
        return {"error": str(e)}
