"""Funções usadas no notebook do tutorial para ler os arquivos de saída do LAMMPS.

Ficam em um arquivo separado para que o notebook mostre apenas o que
importa para a simulação. Leia à vontade: são poucas linhas.
"""
import sys

import numpy as np

# cores usadas nos gráficos (sempre na mesma ordem)
CORES = ['#2a78d6', '#eb6834', '#1baf7a', '#eda100']


def ler_log(arquivo):
    """Lê as tabelas de thermo de um log do LAMMPS.

    Junta as tabelas de todos os comandos run/minimize do arquivo e devolve
    um dicionário {coluna: array}. Passos repetidos entre dois runs seguidos
    aparecem só uma vez.
    """
    dados, colunas, dentro = {}, None, False
    for linha in open(arquivo):
        campos = linha.split()
        if not campos:
            continue
        if campos[0] == 'Step':
            colunas, dentro = campos, True
            for c in colunas:
                dados.setdefault(c, [])
            continue
        if dentro:
            if campos[0] in ('Loop', 'WARNING:', 'ERROR:'):
                dentro = False
                continue
            try:
                valores = [float(v) for v in campos]
            except ValueError:
                continue
            if len(valores) != len(colunas):
                continue
            if dados['Step'] and valores[0] == dados['Step'][-1]:
                continue
            for c, v in zip(colunas, valores):
                dados[c].append(v)
    return {c: np.array(v) for c, v in dados.items()}


def ler_ave_time(arquivo):
    """Lê um arquivo escrito por fix ave/time no modo escalar (uma linha por passo)."""
    return np.loadtxt(arquivo, comments='#')


def ler_ave_time_vetor(arquivo):
    """Lê o último bloco de um arquivo escrito por fix ave/time com mode vector."""
    linhas = [l for l in open(arquivo) if not l.startswith('#')]
    blocos, i = [], 0
    while i < len(linhas):
        passo, nlinhas = map(int, linhas[i].split()[:2])
        tabela = np.array([[float(x) for x in l.split()] for l in linhas[i + 1:i + 1 + nlinhas]])
        blocos.append((passo, tabela))
        i += 1 + nlinhas
    return blocos[-1][1]


def ler_xyz_frames(arquivo):
    """Devolve a lista de quadros (texto) de um arquivo .xyz com vários quadros."""
    linhas = open(arquivo).read().splitlines()
    quadros, i = [], 0
    while i < len(linhas) and linhas[i].strip():
        n = int(linhas[i])
        quadros.append('\n'.join(linhas[i:i + n + 2]))
        i += n + 2
    return quadros


if __name__ == '__main__':
    print(ler_log(sys.argv[1]).keys())
