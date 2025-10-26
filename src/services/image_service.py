import io
import cv2
import numpy as np
from PIL import Image

class ImageService:
    async def preprocess_image(self, image_data: str) -> np.ndarray:
        """
        Pré-processa a imagem recebida em formato base64
        """
        # Aqui você pode adicionar o código de preprocessamento da função preprocess_image
        # que estava anteriormente em utils/image_utils.py
        try:
            image = Image.open(io.BytesIO(image_data))
            return np.array(image)
        except Exception as e:
            raise ValueError(f"Erro ao processar imagem: {str(e)}")

    async def resize_image(self, image: np.ndarray, size: tuple) -> np.ndarray:
        """
        Redimensiona a imagem para o tamanho especificado
        """
        try:
            resized = cv2.resize(image, size, interpolation=cv2.INTER_LINEAR)
            return np.expand_dims(resized, axis=0)
        except Exception as e:
            raise ValueError(f"Erro ao redimensionar imagem: {str(e)}")

    async def convert_to_rgb(self, image: np.ndarray) -> np.ndarray:
        """
        Converte a imagem para RGB se necessário
        """
        if len(image.shape) == 2:  # imagem em escala de cinza
            return cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:  # imagem com canal alpha
            return cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
        return image