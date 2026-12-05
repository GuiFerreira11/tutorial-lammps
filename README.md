# Tutorial de LAMMPS: mistura de etanol e água

Tutorial interativo, em um notebook Jupyter. Ele monta, simula e analisa uma mistura de 40 moléculas de etanol (OPLS-AA) e 300 de água (SPC/E) usando fftool, packmol e LAMMPS, passando por todas as etapas de uma simulação de dinâmica molecular. Os comandos do LAMMPS usados aqui são explicados no tutorial em PDF.

## Etapas

| Etapa | Programa / arquivo            | O que faz                                                            |
| ----- | ----------------------------- | -------------------------------------------------------------------- |
| 1     | `fftool ... --rho 38.0`       | define a caixa e gera `pack.inp`                                     |
| 2     | `packmol < pack.inp`          | posiciona as moléculas (`simbox.xyz`)                                |
| 3     | `fftool ... --lmp --allpairs` | gera `data.lmp`, `pair.lmp` e `in.lmp`                               |
| 4     | `lammps/01_minimizacao.lmp`   | minimização de energia                                               |
| 5     | `lammps/02_nvt.lmp`           | equilibração NVT, 10 ps                                              |
| 6     | `lammps/03_npt.lmp`           | NPT em blocos de 5 ps até a densidade estabilizar; reescala a caixa  |
| 7     | `lammps/04_producao.lmp`      | reequilibração (5 ps) e produção NVT (20 ps): trajetória, g(r) e MSD |

Tempo total: cerca de 5 minutos usando um núcleo de um computador atual. Com mais
processos MPI (variável `NPROC` no início do notebook), o tempo diminui: com 2
processos, cerca de 3 minutos.

## Instalação

Tudo o que o tutorial precisa (LAMMPS, packmol, Python e Jupyter) é instalado em um
ambiente conda, separado do resto do sistema. O fftool já vem dentro do repositório e é
instalado no ambiente pelo próprio notebook (seção 0).

Sistemas suportados: **Linux** e **macOS** (Intel ou Apple Silicon). No **Windows**,
use o WSL (veja abaixo), pois o packmol e o MPI não têm pacotes para Windows no
conda-forge.

### 1. Instalar o Miniforge

Se você ainda não tem o `conda` (ou `mamba`) instalado, instale o
[Miniforge](https://github.com/conda-forge/miniforge), que já vem configurado para o
canal conda-forge. No terminal:

```bash
curl -L -O "https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-$(uname)-$(uname -m).sh"
bash Miniforge3-$(uname)-$(uname -m).sh
```

Aceite a licença, mantenha o diretório padrão e responda `yes` quando o instalador
perguntar se deve inicializar o conda. Feche e abra o terminal novamente.

Se você já usa Anaconda ou Miniconda, pode pular esta etapa; o arquivo
`environment.yml` usa apenas o canal conda-forge.

### 2. Baixar o tutorial

```bash
git clone https://github.com/USUARIO/tutorial-lammps.git
cd tutorial-lammps
```

Sem o `git`, também é possível baixar o repositório como `.zip` pelo botão
_Code → Download ZIP_ do GitHub e descompactá-lo.

### 3. Criar o ambiente

Dentro da pasta do tutorial:

```bash
conda env create -f environment.yml
```

Isso leva alguns minutos e só precisa ser feito uma vez. O ambiente se chama
`tutorial-lammps` e contém o LAMMPS 22Jul2025 (com MPI), o packmol 21.2.1 e o Jupyter.

### 4. Abrir o tutorial

Sempre que for usar o tutorial:

```bash
cd tutorial-lammps
conda activate tutorial-lammps
jupyter lab tutorial.ipynb
```

O Jupyter abre no navegador. Execute as células em ordem com `Shift + Enter`.

As etapas da simulação são feitas no notebook com os mesmos comandos de terminal usados
no dia a dia (`!fftool ...`, `!packmol < pack.inp`, `!mpirun -np 1 lmp -in ...`); o
Python é usado apenas para os gráficos e as análises.

### Windows (WSL)

1. No PowerShell, como administrador, execute `wsl --install` e reinicie o computador.
   Isso instala o Ubuntu.
2. Abra o Ubuntu pelo menu Iniciar e siga as etapas 1 a 4 acima dentro dele.
3. O `jupyter lab` vai mostrar um endereço `http://localhost:8888/...`; abra esse
   endereço no navegador do Windows, caso ele não abra sozinho.

## Estrutura

```
tutorial.ipynb                 notebook do tutorial
environment.yml                ambiente conda (LAMMPS, packmol, Python, Jupyter)
entrada/                       moléculas e campos de força (exemplos do fftool)
lammps/                        arquivos de entrada do LAMMPS, um por etapa
ferramentas/fftool/            fftool (Agilio Padua, licença MIT), versão fixada
ferramentas/utils_lammps.py    funções que leem as saídas do LAMMPS para os gráficos
```

O notebook cria a pasta `simulacao/`, onde são gerados todos os arquivos.

## Executando as etapas no terminal

Todos os comandos do notebook podem ser executados no terminal, basta copiá-los sem o `!`.
Para usar o fftool fora do notebook, instale-o uma vez no ambiente:

```bash
conda activate tutorial-lammps
cp ferramentas/fftool/fftool $CONDA_PREFIX/bin/
chmod +x $CONDA_PREFIX/bin/fftool
```

O fluxo completo, a partir da pasta do tutorial:

```bash
conda activate tutorial-lammps
mkdir simulacao
cp entrada/* lammps/*.lmp simulacao/
cd simulacao
fftool 40 ethanol.xyz 300 spce.zmat --rho 38.0
packmol < pack.inp > packmol.log
fftool 40 ethanol.xyz 300 spce.zmat --rho 38.0 --lmp --allpairs
lmp -in 01_minimizacao.lmp -log 01_min.log
lmp -in 02_nvt.lmp         -log 02_nvt.log
lmp -in 03_npt.lmp         -log 03_npt.log
lmp -in 04_producao.lmp    -log 04_prod.log
```

Para usar 4 processos MPI, troque `lmp` por `mpirun -np 4 lmp`. Os parâmetros principais
são variáveis `index` e podem ser alterados sem editar os arquivos, por exemplo
`-var T 350.0`, `-var bloco 5000 -var tol 0.005` ou `-var nprod 50000`.

## Usando outra instalação do LAMMPS

O notebook executa o LAMMPS como `mpirun -np NPROC lmp`. Para usar uma versão compilada
por você, ela precisa estar no `PATH` com o nome `lmp` (ou troque `lmp` pelo nome do seu
executável nas células das etapas 1 a 4), assim como o `mpirun` e o packmol. As etapas
usam apenas os pacotes `MOLECULE` e `KSPACE` do LAMMPS.

## Problemas comuns

- **`which` não mostra o `lmp` ou o `packmol`, ou aparece `command not found`**: o
  ambiente não foi ativado antes de abrir o Jupyter. Feche o Jupyter, execute `conda activate tutorial-lammps` e
  abra novamente.
- **`conda: command not found`**: o terminal foi aberto antes da instalação do Miniforge,
  ou a inicialização do conda foi recusada. Abra um novo terminal ou execute
  `~/miniforge3/bin/conda init`.
- **A simulação é interrompida com `mpirun` e `NPROC` maior que 1**: use um valor de
  `NPROC` menor ou igual ao número de núcleos do computador.

## Créditos

- fftool e arquivos de moléculas/campos de força em `entrada/`: Agilio Padua,
  <https://github.com/paduagroup/fftool> (licença MIT, ver `ferramentas/fftool/LICENSE`).
  Versão incluída: commit `d89546c` (abril de 2026).
- packmol: L. Martínez et al., _J. Comput. Chem._ 30, 2157 (2009).
- LAMMPS: A. P. Thompson et al., _Comput. Phys. Commun._ 271, 108171 (2022).
