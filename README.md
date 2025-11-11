# Projeto de Navegação de Robô usando Grafos de Visibilidade

## Descrição
Este projeto implementa um sistema de navegação para robôs móveis utilizando **Grafos de Visibilidade** e **Árvores Geradoras Mínimas**. O sistema permite que um robô planeje uma rota livre de colisões em um ambiente com obstáculos poligonais.

## Notebook

O arquivo `pratica2.ipynb` é um **Jupyter Notebook** que contém demonstrações interativas e testes detalhados do projeto. 

### O que contém:

-  **Testes individuais** de cada componente (leitura de mapa, grafo, Kruskal, busca)
-  **Múltiplos cenários** de navegação com diferentes pontos de partida e chegada
-  **Análise de complexidade** dos algoritmos implementados
-  **Validação matemática** das propriedades da árvore geradora mínima
-  **Explicações detalhadas** de cada etapa do processo

O notebook é ideal para **entender o funcionamento interno** do projeto.

## Formato do Arquivo de Mapa

O arquivo `mapa.txt` define o ambiente de navegação:

```
LIMITES <xmin> <ymin> <xmax> <ymax>
OBSTACULO <nome_do_obstaculo>
<x1> <y1>
<x2> <y2>
...
FIM_OBSTACULO
```

### Exemplo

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

Este mapa contém **3 obstáculos** retangulares em um espaço 100x100.

## Visualização

O programa gera uma imagem com **3 subplots**:

### 1. Grafo de Visibilidade
- Mostra todos os vértices dos obstáculos
- Exibe todas as conexões visíveis (linha de visão direta)
- Obstáculos em cinza

### 2. Árvore Geradora Mínima (Kruskal)
- Mostra apenas as arestas da árvore geradora mínima
- Exibe o peso total da árvore
- Conexões em verde

### 3. Caminho de Navegação
- Mostra o caminho encontrado em vermelho
- Marca posição inicial (triângulo verde) e final (estrela vermelha)
- Vértices da árvore em cinza claro

![Exemplo de Visualização](resultado_navegacao.png)

---

## Testes

### Cenário 1: Navegação simples
```python
pos_inicial = (10, 10)
pos_final = (90, 90)
```

### Cenário 2: Navegação com obstáculos no meio
```python
pos_inicial = (5, 5)
pos_final = (95, 95)
```

### Personalizar testes

Edite a função `main()` no arquivo `projeto2.py`:

```python
def main():
    # ... código anterior ...
    
    # Modifique estas linhas:
    pos_inicial = (x_inicial, y_inicial)
    pos_final = (x_final, y_final)
    
    # ... resto do código ...
```

---

## Modificando o Mapa

Para criar seu próprio mapa:

1. Edite o arquivo `mapa.txt`
2. Defina os limites do espaço
3. Adicione obstáculos (mínimo 3) com seus vértices
4. Execute o programa

**OBS**: Existe um arquivo `MAPAS_EXEMPLO.md` como outros exemplos que testei de diferentes mapas.

---

## Algoritmos Implementados

### Grafo de Visibilidade
- **Complexidade**: O(n³), onde n é o número de vértices
- **Método**: Verifica linha de visão entre todos os pares de vértices
- **Detecção de interseção**: Algoritmo de orientação de segmentos

### Kruskal (Árvore Geradora Mínima)
- **Complexidade**: O(E log E)
- **Estrutura de dados**: Union-Find com compressão de caminho
- **Critério**: Menor soma de pesos das arestas

### Busca em Árvore (BFS)
- **Complexidade**: O(V + E), onde V é vértices e E é arestas
- **Garantia**: Encontra o caminho mais curto na árvore
- **Implementação**: Fila + rastreamento de predecessores

---

## Conceitos Teóricos

### Árvore Geradora Mínima
Uma árvore que:
- Conecta todos os vértices do grafo
- Minimiza a soma total dos pesos das arestas
- Não contém ciclos

### Aplicação em Robótica
1. Reduz o espaço de busca (de grafo para árvore)
2. Garante caminhos livres de colisão
3. Eficiente para planejamento em tempo real

## Autor

**Pedro Henrique Santos Resende**  
Projeto desenvolvido para a disciplina de Grafos

**Desenvolvido com ❤️ usando Python e Matplotlib**
