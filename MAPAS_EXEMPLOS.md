# Exemplos de mapas para teste

## Mapa 1: Ambiente de Escritório (Padrão)

```
LIMITES 0 0 100 100
OBSTACULO Prédio_A
20 20
40 20
40 40
20 40
FIM_OBSTACULO
OBSTACULO Torre_Central
45 45
55 45
55 55
45 55
FIM_OBSTACULO
OBSTACULO Casa_B
60 70
80 70
80 85
60 85
FIM_OBSTACULO
```

**Características:**
- 3 obstáculos retangulares
- Espaço 100x100
- Obstáculos de diferentes tamanhos

---

## Mapa 2: Corredor em L

```
LIMITES 0 0 150 150
OBSTACULO Parede_Vertical
40 0
50 0
50 100
40 100
FIM_OBSTACULO
OBSTACULO Parede_Horizontal
50 50
150 50
150 60
50 60
FIM_OBSTACULO
OBSTACULO Obstáculo_Central
70 70
90 70
90 90
70 90
FIM_OBSTACULO
```

**Características:**
- Formato de corredor em L
- Requer navegação em ângulo
- Espaço 150x150

**Teste:**
```
pos_inicial = (10, 10)
pos_final = (140, 140)
```

---

## Mapa 3: Labirinto Simples

```
LIMITES 0 0 200 200
OBSTACULO Parede_Esquerda
30 30
50 30
50 120
30 120
FIM_OBSTACULO
OBSTACULO Parede_Direita
150 80
170 80
170 170
150 170
FIM_OBSTACULO
OBSTACULO Parede_Central
80 50
120 50
120 150
80 150
FIM_OBSTACULO
OBSTACULO Bloqueio_Superior
90 170
110 170
110 190
90 190
FIM_OBSTACULO
FIM_OBSTACULO
```

**Características:**
- 4 obstáculos formando labirinto
- Múltiplos caminhos possíveis
- Espaço 200x200

**Teste:**
```python
pos_inicial = (10, 10)
pos_final = (190, 190)
```

---

## Mapa 4: Ambiente Triangular

```
LIMITES 0 0 120 120
OBSTACULO Triângulo_A
30 30
50 30
40 50
FIM_OBSTACULO
OBSTACULO Triângulo_B
70 40
90 40
80 60
FIM_OBSTACULO
OBSTACULO Triângulo_C
50 70
70 70
60 90
FIM_OBSTACULO
OBSTACULO Retângulo
80 80
100 80
100 100
80 100
FIM_OBSTACULO
```

**Características:**
- Obstáculos triangulares e retangulares
- Testa detecção de interseção com polígonos não-retangulares
- Espaço 120x120