from django.db import models


class Prato(models.Model):
    CATEGORIAS = [
        ("Entrada", "Entrada"),
        ("Prato principal", "Prato principal"),
        ("Sobremesa", "Sobremesa"),
        ("Bebida", "Bebida"),
    ]

    nome = models.CharField(max_length=100)
    descricao = models.CharField(max_length=255, blank=True)
    categoria = models.CharField(max_length=30, choices=CATEGORIAS)
    preco = models.DecimalField(max_digits=7, decimal_places=2)
    disponivel = models.BooleanField(default=True)

    def __str__(self):
        return self.nome
