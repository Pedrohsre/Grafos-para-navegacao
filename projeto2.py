import math
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from collections import defaultdict, deque
from typing import List, Tuple, Dict, Set


class Ponto:
    """Representa um ponto no plano 2D"""
    def __init__(self, x: float, y: float, nome: str = ""):
        self.x = x
        self.y = y
        self.nome = nome
    
    def __repr__(self):
        return f"Ponto({self.x}, {self.y}, '{self.nome}')"
    
    def __eq__(self, other):
        return isinstance(other, Ponto) and self.x == other.x and self.y == other.y
    
    def __hash__(self):
        return hash((self.x, self.y))


class Obstaculo:
    """Representa um obstáculo poligonal no mapa"""
    def __init__(self, vertices: List[Ponto], nome: str = ""):
        self.vertices = vertices
        self.nome = nome
    
    def __repr__(self):
        return f"Obstaculo({self.nome}, {len(self.vertices)} vértices)"


class GrafoVisibilidade:
    """Grafo de visibilidade para navegação de robô"""
    
    def __init__(self):
        self.vertices: List[Ponto] = []
        self.arestas: Dict[Ponto, List[Tuple[Ponto, float]]] = defaultdict(list)
        self.obstaculos: List[Obstaculo] = []
    
    def adicionar_vertice(self, ponto: Ponto):
        if ponto not in self.vertices:
            self.vertices.append(ponto)
    
    def adicionar_aresta(self, p1: Ponto, p2: Ponto, peso: float):
        self.arestas[p1].append((p2, peso))
        self.arestas[p2].append((p1, peso))
    
    def distancia(self, p1: Ponto, p2: Ponto) -> float:
        return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)
    
    def intersecta_segmento(self, p1: Ponto, p2: Ponto, q1: Ponto, q2: Ponto) -> bool:
        """
        Verifica se o segmento p1-p2 intersecta o segmento q1-q2
        Usa o método de orientação e verificação de casos especiais
        """
        def orientacao(a: Ponto, b: Ponto, c: Ponto) -> int:
            """
            Calcula a orientação de três pontos ordenados
            Retorna: 0 -> Colineares, 1 -> Horário, 2 -> Anti-horário
            """
            val = (b.y - a.y) * (c.x - b.x) - (b.x - a.x) * (c.y - b.y)
            if abs(val) < 1e-10:
                return 0
            return 1 if val > 0 else 2
        
        def no_segmento(a: Ponto, b: Ponto, c: Ponto) -> bool:
            """Verifica se o ponto b está no segmento ac"""
            return (min(a.x, c.x) <= b.x <= max(a.x, c.x) and
                    min(a.y, c.y) <= b.y <= max(a.y, c.y))
        
        o1 = orientacao(p1, p2, q1)
        o2 = orientacao(p1, p2, q2)
        o3 = orientacao(q1, q2, p1)
        o4 = orientacao(q1, q2, p2)
        
        # Caso geral
        if o1 != o2 and o3 != o4:
            return True
        
        # Casos especiais (colineares)
        if o1 == 0 and no_segmento(p1, q1, p2):
            return True
        if o2 == 0 and no_segmento(p1, q2, p2):
            return True
        if o3 == 0 and no_segmento(q1, p1, q2):
            return True
        if o4 == 0 and no_segmento(q1, p2, q2):
            return True
        
        return False
    
    def segmento_visivel(self, p1: Ponto, p2: Ponto) -> bool:
        """
        Verifica se o segmento entre p1 e p2 é visível
        (não intersecta nenhum obstáculo)
        """
        # Ignora se são o mesmo ponto
        if p1 == p2:
            return False
        
        # Verifica intersecção com cada aresta de cada obstáculo
        for obstaculo in self.obstaculos:
            n = len(obstaculo.vertices)
            for i in range(n):
                v1 = obstaculo.vertices[i]
                v2 = obstaculo.vertices[(i + 1) % n]
                
                # Ignora arestas que compartilham vértices
                if (p1 == v1 or p1 == v2 or p2 == v1 or p2 == v2):
                    continue
                
                if self.intersecta_segmento(p1, p2, v1, v2):
                    return False
        
        return True
    
    def construir_grafo_visibilidade(self):
        """
        Constrói o grafo de visibilidade conectando todos os vértices
        que têm linha de visão direta
        """
        # Adiciona todos os vértices dos obstáculos
        for obstaculo in self.obstaculos:
            for vertice in obstaculo.vertices:
                self.adicionar_vertice(vertice)
        
        # Conecta todos os pares de vértices visíveis
        n = len(self.vertices)
        for i in range(n):
            for j in range(i + 1, n):
                p1 = self.vertices[i]
                p2 = self.vertices[j]
                
                if self.segmento_visivel(p1, p2):
                    distancia = self.distancia(p1, p2)
                    self.adicionar_aresta(p1, p2, distancia)
    
    def obter_todas_arestas(self) -> List[Tuple[Ponto, Ponto, float]]:
        """Retorna todas as arestas do grafo"""
        arestas = []
        visitadas = set()
        
        for origem in self.arestas:
            for destino, peso in self.arestas[origem]:
                aresta = tuple(sorted([id(origem), id(destino)]))
                if aresta not in visitadas:
                    visitadas.add(aresta)
                    arestas.append((origem, destino, peso))
        
        return arestas


class UnionFind:
    """Estrutura de dados Union-Find para o algoritmo de Kruskal"""
    
    def __init__(self, vertices: List[Ponto]):
        self.pai = {v: v for v in vertices}
        self.rank = {v: 0 for v in vertices}
    
    def encontrar(self, v: Ponto) -> Ponto:
        """Encontra a raiz do conjunto de v com compressão de caminho"""
        if self.pai[v] != v:
            self.pai[v] = self.encontrar(self.pai[v])
        return self.pai[v]
    
    def unir(self, v1: Ponto, v2: Ponto) -> bool:
        """Une os conjuntos de v1 e v2, retorna True se eram diferentes"""
        raiz1 = self.encontrar(v1)
        raiz2 = self.encontrar(v2)
        
        if raiz1 == raiz2:
            return False
        
        # União por rank
        if self.rank[raiz1] < self.rank[raiz2]:
            self.pai[raiz1] = raiz2
        elif self.rank[raiz1] > self.rank[raiz2]:
            self.pai[raiz2] = raiz1
        else:
            self.pai[raiz2] = raiz1
            self.rank[raiz1] += 1
        
        return True


class ArvoreGeradora:
    """Árvore Geradora Mínima construída a partir do grafo de visibilidade"""
    
    def __init__(self):
        self.vertices: List[Ponto] = []
        self.arestas: Dict[Ponto, List[Tuple[Ponto, float]]] = defaultdict(list)
        self.peso_total = 0.0
    
    def adicionar_vertice(self, ponto: Ponto):
        """Adiciona um vértice à árvore"""
        if ponto not in self.vertices:
            self.vertices.append(ponto)
    
    def adicionar_aresta(self, p1: Ponto, p2: Ponto, peso: float):
        """Adiciona uma aresta bidirecional à árvore"""
        self.arestas[p1].append((p2, peso))
        self.arestas[p2].append((p1, peso))
        self.peso_total += peso
    
    def distancia(self, p1: Ponto, p2: Ponto) -> float:
        """Calcula a distância euclidiana entre dois pontos"""
        return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)


def kruskal(grafo: GrafoVisibilidade) -> ArvoreGeradora:
    """
    Implementa o algoritmo de Kruskal para encontrar a Árvore Geradora Mínima
    """
    arvore = ArvoreGeradora()
    
    # Adiciona todos os vértices à árvore
    for vertice in grafo.vertices:
        arvore.adicionar_vertice(vertice)
    
    # Obtém todas as arestas e ordena por peso
    arestas = grafo.obter_todas_arestas()
    arestas.sort(key=lambda x: x[2])  # Ordena por peso
    
    # Inicializa Union-Find
    uf = UnionFind(grafo.vertices)
    
    # Processa cada aresta em ordem crescente de peso
    for origem, destino, peso in arestas:
        # Se os vértices estão em componentes diferentes, adiciona a aresta
        if uf.unir(origem, destino):
            arvore.adicionar_aresta(origem, destino, peso)
            
            # Se já temos n-1 arestas, a árvore está completa
            if len(arvore.vertices) > 0 and \
               sum(len(vizinhos) for vizinhos in arvore.arestas.values()) // 2 == len(arvore.vertices) - 1:
                break
    
    return arvore


def vertice_mais_proximo(posicao: Tuple[float, float], arvore: ArvoreGeradora) -> Ponto:
    """
    Encontra o vértice da árvore mais próximo de uma posição dada
    """
    if not arvore.vertices:
        raise ValueError("A árvore não possui vértices")
    
    x, y = posicao
    ponto_ref = Ponto(x, y)
    
    vertice_mais_prox = None
    menor_distancia = float('inf')
    
    for vertice in arvore.vertices:
        dist = arvore.distancia(ponto_ref, vertice)
        if dist < menor_distancia:
            menor_distancia = dist
            vertice_mais_prox = vertice
    
    return vertice_mais_prox


def buscar_caminho_arvore(inicio: Ponto, fim: Ponto, arvore: ArvoreGeradora) -> List[Ponto]:
    """
    Busca em largura (BFS) para encontrar o caminho entre dois vértices na árvore
    """
    if inicio not in arvore.vertices or fim not in arvore.vertices:
        raise ValueError("Vértices de início ou fim não estão na árvore")
    
    if inicio == fim:
        return [inicio]
    
    # BFS
    fila = deque([inicio])
    visitados = {inicio}
    pai = {inicio: None}
    
    encontrado = False
    while fila and not encontrado:
        vertice_atual = fila.popleft()
        
        for vizinho, _ in arvore.arestas[vertice_atual]:
            if vizinho not in visitados:
                visitados.add(vizinho)
                pai[vizinho] = vertice_atual
                fila.append(vizinho)
                
                if vizinho == fim:
                    encontrado = True
                    break
    
    # Reconstrói o caminho
    if not encontrado:
        return []  # Não há caminho
    
    caminho = []
    atual = fim
    while atual is not None:
        caminho.append(atual)
        atual = pai[atual]
    
    caminho.reverse()
    return caminho


def ler_mapa(arquivo: str) -> Tuple[List[Obstaculo], Tuple[float, float, float, float]]:
    """
    Lê o arquivo de mapa e retorna a lista de obstáculos e os limites do mapa
    
    Formato do arquivo:
    LIMITES <xmin> <ymin> <xmax> <ymax>
    OBSTACULO <nome>
    <x1> <y1>
    <x2> <y2>
    ...
    FIM_OBSTACULO
    """
    obstaculos = []
    limites = (0, 0, 100, 100)  # Padrão
    
    with open(arquivo, 'r', encoding='utf-8') as f:
        linhas = f.readlines()
    
    i = 0
    while i < len(linhas):
        linha = linhas[i].strip()
        
        if linha.startswith('LIMITES'):
            partes = linha.split()
            limites = (float(partes[1]), float(partes[2]), 
                      float(partes[3]), float(partes[4]))
        
        elif linha.startswith('OBSTACULO'):
            nome = linha.split(maxsplit=1)[1] if len(linha.split()) > 1 else f"Obstáculo {len(obstaculos)+1}"
            vertices = []
            i += 1
            
            while i < len(linhas) and not linhas[i].strip().startswith('FIM_OBSTACULO'):
                coords = linhas[i].strip().split()
                if len(coords) == 2:
                    x, y = float(coords[0]), float(coords[1])
                    vertices.append(Ponto(x, y, f"{nome}_v{len(vertices)}"))
                i += 1
            
            if vertices:
                obstaculos.append(Obstaculo(vertices, nome))
        
        i += 1
    
    return obstaculos, limites


def plotar_mapa(grafo: GrafoVisibilidade, arvore: ArvoreGeradora, 
                caminho: List[Ponto], limites: Tuple[float, float, float, float],
                pos_inicial: Tuple[float, float] = None, 
                pos_final: Tuple[float, float] = None):
    """
    Plota o mapa com obstáculos, grafo de visibilidade, árvore e caminho
    """
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    xmin, ymin, xmax, ymax = limites
    
    # Subplot 1: Grafo de Visibilidade
    ax1 = axes[0]
    ax1.set_xlim(xmin - 5, xmax + 5)
    ax1.set_ylim(ymin - 5, ymax + 5)
    ax1.set_aspect('equal')
    ax1.set_title('Grafo de Visibilidade', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    
    # Desenha obstáculos
    for obstaculo in grafo.obstaculos:
        vertices_x = [v.x for v in obstaculo.vertices] + [obstaculo.vertices[0].x]
        vertices_y = [v.y for v in obstaculo.vertices] + [obstaculo.vertices[0].y]
        polygon = patches.Polygon(list(zip(vertices_x, vertices_y)), 
                                 closed=True, fill=True, 
                                 facecolor='gray', edgecolor='black', 
                                 linewidth=2, alpha=0.7)
        ax1.add_patch(polygon)
    
    # Desenha arestas do grafo de visibilidade
    for origem in grafo.arestas:
        for destino, _ in grafo.arestas[origem]:
            ax1.plot([origem.x, destino.x], [origem.y, destino.y], 
                    'b-', alpha=0.2, linewidth=0.5)
    
    # Desenha vértices
    for vertice in grafo.vertices:
        ax1.plot(vertice.x, vertice.y, 'ro', markersize=5)
    
    # Subplot 2: Árvore Geradora Mínima
    ax2 = axes[1]
    ax2.set_xlim(xmin - 5, xmax + 5)
    ax2.set_ylim(ymin - 5, ymax + 5)
    ax2.set_aspect('equal')
    ax2.set_title(f'Árvore Geradora Mínima (Kruskal)\nPeso Total: {arvore.peso_total:.2f}', 
                  fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    # Desenha obstáculos
    for obstaculo in grafo.obstaculos:
        vertices_x = [v.x for v in obstaculo.vertices] + [obstaculo.vertices[0].x]
        vertices_y = [v.y for v in obstaculo.vertices] + [obstaculo.vertices[0].y]
        polygon = patches.Polygon(list(zip(vertices_x, vertices_y)), 
                                 closed=True, fill=True, 
                                 facecolor='gray', edgecolor='black', 
                                 linewidth=2, alpha=0.7)
        ax2.add_patch(polygon)
    
    # Desenha arestas da árvore
    for origem in arvore.arestas:
        for destino, _ in arvore.arestas[origem]:
            ax2.plot([origem.x, destino.x], [origem.y, destino.y], 
                    'g-', linewidth=2, alpha=0.7)
    
    # Desenha vértices
    for vertice in arvore.vertices:
        ax2.plot(vertice.x, vertice.y, 'ro', markersize=6)
    
    # Subplot 3: Caminho Encontrado
    ax3 = axes[2]
    ax3.set_xlim(xmin - 5, xmax + 5)
    ax3.set_ylim(ymin - 5, ymax + 5)
    ax3.set_aspect('equal')
    ax3.set_title('Caminho de Navegação', fontsize=14, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    
    # Desenha obstáculos
    for obstaculo in grafo.obstaculos:
        vertices_x = [v.x for v in obstaculo.vertices] + [obstaculo.vertices[0].x]
        vertices_y = [v.y for v in obstaculo.vertices] + [obstaculo.vertices[0].y]
        polygon = patches.Polygon(list(zip(vertices_x, vertices_y)), 
                                 closed=True, fill=True, 
                                 facecolor='gray', edgecolor='black', 
                                 linewidth=2, alpha=0.7)
        ax3.add_patch(polygon)
    
    # Desenha árvore em cinza claro
    for origem in arvore.arestas:
        for destino, _ in arvore.arestas[origem]:
            ax3.plot([origem.x, destino.x], [origem.y, destino.y], 
                    'lightgray', linewidth=1, alpha=0.5)
    
    # Desenha caminho
    if caminho:
        for i in range(len(caminho) - 1):
            ax3.plot([caminho[i].x, caminho[i+1].x], 
                    [caminho[i].y, caminho[i+1].y], 
                    'r-', linewidth=3, alpha=0.8)
        
        # Marca início e fim
        ax3.plot(caminho[0].x, caminho[0].y, 'go', markersize=12, label='Início')
        ax3.plot(caminho[-1].x, caminho[-1].y, 'rs', markersize=12, label='Fim')
    
    # Desenha posições iniciais/finais se fornecidas
    if pos_inicial:
        ax3.plot(pos_inicial[0], pos_inicial[1], 'g^', markersize=15, 
                label='Posição Inicial', alpha=0.7)
    if pos_final:
        ax3.plot(pos_final[0], pos_final[1], 'r*', markersize=15, 
                label='Posição Final', alpha=0.7)
    
    ax3.legend(loc='upper right')
    
    plt.tight_layout()
    plt.savefig('resultado_navegacao.png', dpi=150, bbox_inches='tight')
    plt.show()


def main():
    """Função principal que executa todo o pipeline"""
    
    print("=" * 60)
    print("PROJETO DE NAVEGAÇÃO DE ROBÔ")
    print("Grafos de Visibilidade e Árvore Geradora Mínima")
    print("=" * 60)
    
    # 1. Lê o mapa
    print("\n[1] Lendo arquivo de mapa...")
    try:
        obstaculos, limites = ler_mapa('mapa.txt')
        print(f"  - Número de obstáculos: {len(obstaculos)}")
        print(f"  - Limites: {limites}")
        for i, obs in enumerate(obstaculos):
            print(f"  - {obs.nome}: {len(obs.vertices)} vértices")
    except FileNotFoundError:
        print("✗ Arquivo 'mapa.txt' não encontrado!")
        print("  Crie o arquivo de mapa primeiro.")
        return
    
    # 2. Cria o grafo de visibilidade
    print("\n[2] Construindo grafo de visibilidade...")
    grafo = GrafoVisibilidade()
    grafo.obstaculos = obstaculos
    grafo.construir_grafo_visibilidade()
    print(f"Grafo construído!")
    print(f"  - Vértices: {len(grafo.vertices)}")
    num_arestas = sum(len(vizinhos) for vizinhos in grafo.arestas.values()) // 2
    print(f"  - Arestas: {num_arestas}")
    
    # 3. Aplica Kruskal
    print("\n[3] Aplicando algoritmo de Kruskal...")
    arvore = kruskal(grafo)
    print(f"Árvore geradora mínima construída!")
    print(f"  - Vértices: {len(arvore.vertices)}")
    num_arestas_arvore = sum(len(vizinhos) for vizinhos in arvore.arestas.values()) // 2
    print(f"  - Arestas: {num_arestas_arvore}")
    print(f"  - Peso total: {arvore.peso_total:.2f}")
    
    # 4. Define posições inicial e final
    print("\n[4] Definindo posições de navegação...")
    pos_inicial = (10, 10)  # Posição inicial do robô
    pos_final = (90, 90)    # Posição final desejada
    print(f"  - Posição inicial: {pos_inicial}")
    print(f"  - Posição final: {pos_final}")
    
    # 5. Encontra vértices mais próximos
    print("\n[5] Encontrando vértices mais próximos...")
    vertice_inicial = vertice_mais_proximo(pos_inicial, arvore)
    vertice_final = vertice_mais_proximo(pos_final, arvore)
    print(f"  - Vértice inicial: ({vertice_inicial.x:.2f}, {vertice_inicial.y:.2f})")
    print(f"  - Vértice final: ({vertice_final.x:.2f}, {vertice_final.y:.2f})")
    
    # 6. Busca o caminho
    print("\n[6] Buscando caminho na árvore...")
    caminho = buscar_caminho_arvore(vertice_inicial, vertice_final, arvore)
    if caminho:
        print(f"Caminho encontrado!")
        print(f"  - Comprimento: {len(caminho)} vértices")
        print(f"  - Caminho: ", end="")
        for i, p in enumerate(caminho):
            if i > 0:
                print(" → ", end="")
            print(f"({p.x:.1f}, {p.y:.1f})", end="")
        print()
        
        # Calcula distância total
        dist_total = 0
        for i in range(len(caminho) - 1):
            dist_total += arvore.distancia(caminho[i], caminho[i+1])
        print(f"  - Distância total: {dist_total:.2f}")
    else:
        print("✗ Nenhum caminho encontrado!")
    
    # 7. Plota o resultado
    print("\n[7] Gerando visualização...")
    plotar_mapa(grafo, arvore, caminho, limites, pos_inicial, pos_final)
    print("Imagem salva como 'resultado_navegacao.png'")
    
    print("\n" + "=" * 60)
    print("PROCESSAMENTO CONCLUÍDO!")
    print("=" * 60)


if __name__ == "__main__":
    main()
