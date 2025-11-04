import numpy as np
import io
from PIL import Image

def preprocess_image(image_bytes: bytes) -> bytes:
    try:

        image = Image.open(io.BytesIO(image_bytes))
        
        if image.mode != 'RGB':
            image = image.convert('RGB')
            
        image_array = np.array(image)
        
        normalized_image = image_array.astype(float) / 255.0
        
        normalized_image = (normalized_image * 255).astype(np.uint8)
        img = Image.fromarray(normalized_image)
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        
        return img_byte_arr.getvalue()
        
    except Exception as e:
        raise Exception(f"Erro no pré-processamento da imagem: {str(e)}")