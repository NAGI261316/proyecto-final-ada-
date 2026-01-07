# ========================================
# VISUALIZACIÓN DE COMUNIDADES - NEWMAN
# ========================================

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import numpy as np
import os
import sys

# Importar resultados de correlación
sys.path.append('.')
from analisis_correlacion_pearson import resultados_pearson, particiones_analizar

# Cargar resultados de Newman
try:
    from algoritmo_newman import resultados_newman
except ImportError:
    print("Error: No se encontraron resultados de Newman")
    sys.exit(1)

def visualizar_comunidades_por_particion():
    """Genera visualizaciones de grafos coloreados por comunidades para cada partición."""

    print("\n" + "="*80)
    print("VISUALIZACIÓN DE COMUNIDADES - ALGORITMO DE NEWMAN")
    print("="*80)

    if not resultados_newman:
        print("No se encontraron resultados de Newman.")
        return

    # Crear directorio si no existe
    os.makedirs('../results', exist_ok=True)

    for partition_name, comunidades in resultados_newman.items():
        print(f"\nProcesando partición: {partition_name}")

        # Obtener datos de la partición
        if partition_name not in resultados_pearson:
            print(f"  ⚠️  No se encontraron datos de correlación para {partition_name}")
            continue

        data = resultados_pearson[partition_name]
        aristas = data.get('aristas', [])
        threshold = data.get('threshold', 0.01)

        # Crear grafo
        G = nx.Graph()
        for u, v, w in aristas:
            G.add_edge(u, v, weight=w)

        if len(G.nodes()) == 0:
            print(f"  ⚠️  Grafo vacío para {partition_name}")
            continue

        # Obtener comunidades
        comunidades_lista = list(comunidades)
        num_comunidades = len(comunidades_lista)

        # Crear diccionario de colores para comunidades
        colores = plt.cm.tab20(np.linspace(0, 1, num_comunidades))
        color_map = {}
        for idx, comunidad in enumerate(comunidades_lista):
            for nodo in comunidad:
                color_map[nodo] = colores[idx]

        # Posiciones usando spring layout
        pos = nx.spring_layout(G, seed=42, k=1/np.sqrt(len(G.nodes())), iterations=50)

        # Crear figura
        plt.figure(figsize=(12, 10))

        # Dibujar nodos coloreados por comunidad
        node_colors = [color_map.get(node, 'gray') for node in G.nodes()]

        # Dibujar aristas con grosor según peso
        edges = G.edges()
        weights = [G[u][v]['weight'] * 2 for u, v in edges]  # Escalar pesos

        nx.draw_networkx_edges(G, pos, width=weights, alpha=0.6, edge_color='gray')

        # Dibujar nodos
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=300, alpha=0.8)

        # Etiquetas de nodos (solo si no son muchos)
        if len(G.nodes()) <= 50:
            nx.draw_networkx_labels(G, pos, font_size=8, font_weight='bold')

        # Título
        plt.title(f'Comunidades - {partition_name}\n{num_comunidades} comunidades detectadas', fontsize=14, pad=20)

        # Leyenda
        legend_elements = [plt.Line2D([0], [0], marker='o', color='w',
                                     markerfacecolor=colores[i], markersize=10,
                                     label=f'Comunidad {i+1} ({len(comunidades_lista[i])} nodos)')
                          for i in range(num_comunidades)]
        plt.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(1.15, 1))

        plt.axis('off')
        plt.tight_layout()

        # Guardar imagen
        filename = f'../results/comunidades_{partition_name}.png'
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()

        print(f"  ✓ Visualización guardada: {filename}")
        print(f"    - Nodos: {len(G.nodes())}")
        print(f"    - Aristas: {len(G.edges())}")
        print(f"    - Comunidades: {num_comunidades}")

    print("\n" + "="*80)
    print("✅ VISUALIZACIÓN DE COMUNIDADES COMPLETADA")
    print("="*80)

if __name__ == "__main__":
    visualizar_comunidades_por_particion()