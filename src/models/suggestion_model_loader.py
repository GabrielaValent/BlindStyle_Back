import torch

class SuggestionModel:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = torch.load("", map_location=self.device, weights_only=False)
        self.model.eval()

    def predict(self, item):
        """
        Executa inferência no modelo para sugerir roupas compatíveis
        """
        # Exemplo genérico — adapte ao formato do seu modelo
        with torch.no_grad():
            input_tensor = self._prepare_input(item)
            output = self.model(input_tensor)
            suggested_items = self._process_output(output)

        return {
            "suggested_items": suggested_items,
            "description": f"Combinações sugeridas para {item.name}: {', '.join(suggested_items)}"
        }

    def _prepare_input(self, item):
        # Converter item em tensor (exemplo — ajuste conforme o modelo)
        # Por exemplo, encode de features (cor, categoria, textura etc.)
        return torch.tensor(item.feature_vector).unsqueeze(0).float().to(self.device)

    def _process_output(self, output):
        # Retorna os IDs ou nomes das peças sugeridas (simulação)
        top_indices = output.topk(3).indices.tolist()[0]
        return [f"item_{i}" for i in top_indices]
