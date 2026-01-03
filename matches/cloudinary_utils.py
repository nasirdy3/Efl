"""
Cloudinary Upload Utilities for EFL Platform
Handles video and image uploads to Cloudinary with compression and thumbnail generation.
"""
import cloudinary
import cloudinary.uploader
import cloudinary.api
from django.conf import settings
import os
import logging

logger = logging.getLogger(__name__)


def upload_match_video(video_file, match_id, user_id, quality='720p'):
    """
    Upload match recording video to Cloudinary.
    
    Args:
        video_file: File object (from Django request.FILES or file path)
        match_id: Match ID for organizing uploads
        user_id: Uploader user ID
        quality: Target quality (720p, 1080p, 1440p)
    
    Returns:
        dict: Contains cloudinary_url, cloudinary_public_id, thumbnail_url, duration, file_size
    """
    try:
        # Configure quality transformations
        quality_settings = {
            '720p': {'width': 1280, 'height': 720, 'bit_rate': '2500k'},
            '1080p': {'width': 1920, 'height': 1080, 'bit_rate': '5000k'},
            '1440p': {'width': 2560, 'height': 1440, 'bit_rate': '8000k'},
        }
        
        target_quality = quality_settings.get(quality, quality_settings['720p'])
        
        # Upload video with transformations
        upload_result = cloudinary.uploader.upload(
            video_file,
            resource_type="video",
            folder=f"match_recordings/user_{user_id}",
            public_id=f"match_{match_id}_{user_id}",
            overwrite=True,
            eager=[
                # Generate optimized version
                {
                    'width': target_quality['width'],
                    'height': target_quality['height'],
                    'crop': 'limit',
                    'quality': 'auto:good',
                    'format': 'mp4'
                },
                # Generate thumbnail at 5 seconds
                {
                    'width': 640,
                    'height': 360,
                    'crop': 'fill',
                    'start_offset': '5',
                    'format': 'jpg'
                }
            ],
            eager_async=False,  # Wait for transformations
            type='upload'
        )
        
        # Generate thumbnail URL
        thumbnail_url = cloudinary.CloudinaryVideo(upload_result['public_id']).build_url(
            start_offset='5',
            width=640,
            height=360,
            crop='fill',
            format='jpg'
        )
        
        logger.info(f"Video uploaded successfully: {upload_result['public_id']}")
        
        return {
            'cloudinary_url': upload_result['secure_url'],
            'cloudinary_public_id': upload_result['public_id'],
            'thumbnail_url': thumbnail_url,
            'duration': upload_result.get('duration', 0),
            'file_size': upload_result.get('bytes', 0),
            'format': upload_result.get('format', 'mp4'),
        }
        
    except Exception as e:
        logger.error(f"Failed to upload video: {str(e)}")
        raise Exception(f"Cloudinary upload failed: {str(e)}")


def upload_image(image_file, folder="images", public_id=None):
    """
    Upload image to Cloudinary (avatars, screenshots, etc.).
    
    Args:
        image_file: Image file object or path
        folder: Cloudinary folder name
        public_id: Optional custom public ID
    
    Returns:
        dict: Contains cloudinary_url and cloudinary_public_id
    """
    try:
        upload_params = {
            'resource_type': 'image',
            'folder': folder,
            'overwrite': True,
            'quality': 'auto:good',
            'fetch_format': 'auto',
        }
        
        if public_id:
            upload_params['public_id'] = public_id
        
        upload_result = cloudinary.uploader.upload(image_file, **upload_params)
        
        logger.info(f"Image uploaded successfully: {upload_result['public_id']}")
        
        return {
            'cloudinary_url': upload_result['secure_url'],
            'cloudinary_public_id': upload_result['public_id'],
        }
        
    except Exception as e:
        logger.error(f"Failed to upload image: {str(e)}")
        raise Exception(f"Cloudinary image upload failed: {str(e)}")


def delete_media(public_id, resource_type='video'):
    """
    Delete media from Cloudinary.
    
    Args:
        public_id: Cloudinary public ID
        resource_type: 'video' or 'image'
    
    Returns:
        bool: True if successful
    """
    try:
        result = cloudinary.uploader.destroy(
            public_id,
            resource_type=resource_type,
            invalidate=True
        )
        
        if result.get('result') == 'ok':
            logger.info(f"Media deleted successfully: {public_id}")
            return True
        else:
            logger.warning(f"Failed to delete media: {public_id} - {result}")
            return False
            
    except Exception as e:
        logger.error(f"Error deleting media {public_id}: {str(e)}")
        return False


def generate_thumbnail_url(public_id, width=640, height=360):
    """
    Generate a thumbnail URL for a video.
    
    Args:
        public_id: Cloudinary public ID of the video
        width: Thumbnail width
        height: Thumbnail height
    
    Returns:
        str: Thumbnail URL
    """
    try:
        from cloudinary import CloudinaryVideo
        
        thumbnail_url = CloudinaryVideo(public_id).build_url(
            start_offset='5',
            width=width,
            height=height,
            crop='fill',
            format='jpg'
        )
        
        return thumbnail_url
    except Exception as e:
        logger.error(f"Failed to generate thumbnail URL: {str(e)}")
        return ""


def get_video_info(public_id):
    """
    Get video information from Cloudinary.
    
    Args:
        public_id: Cloudinary public ID
    
    Returns:
        dict: Video metadata
    """
    try:
        result = cloudinary.api.resource(
            public_id,
            resource_type='video'
        )
        
        return {
            'url': result.get('secure_url'),
            'duration': result.get('duration'),
            'width': result.get('width'),
            'height': result.get('height'),
            'format': result.get('format'),
            'bytes': result.get('bytes'),
            'created_at': result.get('created_at'),
        }
    except Exception as e:
        logger.error(f"Failed to get video info: {str(e)}")
        return {}
