"""Exportação de relatórios fictícios em PDF, sem acesso a sistemas externos."""
import argparse
import logging
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent


def limpar_nome(texto):
    return re.sub(r'[\\/:*?"<>|\x00-\x1f]', '-', str(texto)).strip(' .') or 'sem-nome'


def caminho_relatorio(pasta, dados):
    turma, disciplina, ano, bimestre, id_ = (limpar_nome(dados[k]) for k in
        ('turma', 'disciplina', 'ano', 'bimestre', 'id'))
    nome = f'{turma} - {bimestre}º Bimestre - {disciplina} - {ano} - ID {id_}.pdf'
    return pasta / ano / turma / nome


def pdf_valido(caminho):
    if not caminho.is_file():
        return False
    with caminho.open('rb') as arquivo:
        return arquivo.read(5) == b'%PDF-'


def executar(pasta, executavel=None):
    from playwright.sync_api import sync_playwright
    totais = dict(salvos=0, existentes=0, indisponiveis=0, erros=0)
    html = (BASE / 'demo.html').read_text(encoding='utf-8')

    def abrir(pagina, id_=None):
        # Renderiza somente o HTML local, sem navegar para serviços externos.
        pagina.goto("about:blank")
        pagina.set_content(html.replace("new URLSearchParams(location.search).get('id')", json.dumps(id_)))
    with sync_playwright() as p:
        opcoes = {'headless': True}
        if executavel:
            opcoes['executable_path'] = executavel
        navegador = p.chromium.launch(**opcoes)
        try:
            painel = navegador.new_page()
            relatorio = navegador.new_page()
            abrir(painel)
            turmas = painel.locator('#turma option').all_text_contents()
            for turma in turmas:
                painel.locator('#turma').select_option(label=turma)
                linhas = painel.locator('#lista tr')
                for linha in linhas.all():
                    # Cada linha possui seus próprios metadados: não buscamos a primeira
                    # disciplina da página nem subimos para um ancestral compartilhado.
                    dados = {k: linha.get_attribute('data-report-' + k if k == 'id' else 'data-' + k)
                             for k in ('id', 'turma', 'disciplina', 'bimestre', 'ano')}
                    destino = caminho_relatorio(pasta, dados)
                    temporario = destino.with_suffix('.tmp')
                    try:
                        if pdf_valido(destino):
                            totais['existentes'] += 1
                            logging.info('JÁ EXISTE | %s', destino.name)
                            continue
                        abrir(relatorio, dados['id'])
                        if relatorio.locator('[data-unavailable]').count():
                            totais['indisponiveis'] += 1
                            logging.warning('INDISPONÍVEL | ID %s', dados['id'])
                            continue
                        documento = relatorio.locator('article[data-report-id]')
                        if documento.get_attribute('data-report-id') != dados['id'] or documento.locator('[data-discipline]').inner_text() != dados['disciplina']:
                            raise ValueError('Identificação divergente')
                        destino.parent.mkdir(parents=True, exist_ok=True)
                        relatorio.pdf(path=str(temporario), format='A4', print_background=True)
                        if not pdf_valido(temporario):
                            raise ValueError('PDF inválido')
                        temporario.replace(destino)
                        totais['salvos'] += 1
                        logging.info('SALVO | %s', destino.name)
                    except Exception:
                        totais['erros'] += 1
                        logging.exception('ERRO | ID %s', dados['id'])
                    finally:
                        temporario.unlink(missing_ok=True)
        finally:
            navegador.close()
    return totais


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida', type=Path, default=BASE / 'pdfs')
    parser.add_argument('--chromium', help='Caminho opcional para Chromium instalado')
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format='%(levelname)s | %(message)s')
    resumo = executar(args.saida, args.chromium)
    print('Resumo:', resumo)
    raise SystemExit(1 if resumo['erros'] else 0)
