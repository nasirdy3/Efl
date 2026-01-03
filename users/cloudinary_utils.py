"""
Cloudinary Upload Utilities for User Profile Images
"""
import cloudinary
import cloudinary.uploader
import logging

logger = logging.getLogger(__name__)


def upload_avatar(image_file, user_id):
    """
    Upload user avatar to Cloudinary.
    
    Args:
        image_file: Image file object
        user_id: User ID
    
    Returns:
        dict: Contains cloudinary_url and cloudinary_public_id
    """
    try:
        upload_result = cloudinary.uploader.upload(
            image_file,
            resource_type='image',
            folder='avatars',
            public_id=f'user_{user_id}',
            overwrite=True,
            transformation=[
                {'width': 400, 'height': 400, 'crop': 'fill', 'gravity': 'face'},
                {'quality': 'auto:good'},
                {'fetch_format': 'auto'}
            ]
        )
        
        logger.info(f"Avatar uploaded for user {user_id}: {upload_result['public_id']}")
        
        return {
            'cloudinary_url': upload_result['secure_url'],
            'cloudinary_public_id': upload_result['public_id'],
        }
        
    except Exception as e:
        logger.error(f"Failed to upload avatar for user {user_id}: {str(e)}")
        raise Exception(f"Avatar upload failed: {str(e)}")


def delete_avatar(public_id):
    """
    Delete avatar from Cloudinary.
    
    Args:
        public_id: Cloudinary public ID
    
    Returns:
        bool: True if successful
    """
    try:
        result = cloudinary.uploader.destroy(
            public_id,
            resource_type='image',
            invalidate=True
        )
        
        return result.get('result') == 'ok'
        
    except Exception as e:
        logger.error(f"Error deleting avatar {public_id}: {str(e)}")
        return False
