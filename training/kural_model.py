"""
KURAL RoBERTa 7D Regression Model
- Attention-mask-aware mean pooling
- Projection + LayerNorm + Dropout
- 7-output regression head (Sigmoid output)
"""
import torch
import torch.nn as nn
from transformers import RobertaModel, RobertaConfig

DIMS = [
    "Stress", "Anxiety", "Depressive Affect",
    "Positive Affect", "Cognitive Clarity",
    "Social Connectedness", "Motivation",
]

class KuralRoberta7D(nn.Module):
    def __init__(self, model_name="roberta-base", dropout=0.2, hidden=256):
        super().__init__()
        self.roberta = RobertaModel.from_pretrained(model_name)
        hidden_size = self.roberta.config.hidden_size  # 768 for base

        self.projection = nn.Sequential(
            nn.Linear(hidden_size, hidden),
            nn.LayerNorm(hidden),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden, 7),
            nn.Sigmoid(),  # outputs in [0,1] for each dimension
        )

    def mean_pool(self, token_embeddings, attention_mask):
        """Attention-mask-aware mean pooling."""
        mask = attention_mask.unsqueeze(-1).float()
        summed = (token_embeddings * mask).sum(dim=1)
        counts = mask.sum(dim=1).clamp(min=1e-9)
        return summed / counts

    def forward(self, input_ids, attention_mask):
        outputs = self.roberta(input_ids=input_ids, attention_mask=attention_mask)
        pooled = self.mean_pool(outputs.last_hidden_state, attention_mask)
        return self.projection(pooled)  # (batch, 7)
