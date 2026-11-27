#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Controle de consumo de energia para vários usuários.

O programa usa um arquivo JSON (dados_energia.json) como banco de dados,
ordenação por inserção implementada manualmente e busca binária por ID.
Não utiliza sort() nem sorted().
"""

import json
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

ARQUIVO_DADOS = Path(__file__).with_name("dados_energia.json")
ESTRUTURA_INICIAL = {
    "usuarios": [],
    "aparelhos": [],
    "usos": [],
    "contas": [],
}
CENTAVO = Decimal("0.01")


def salvar_dados(dados):
    """Grava o banco em JSON, mantendo caracteres acentuados."""
    arquivo_temporario = ARQUIVO_DADOS.with_suffix(".tmp")
    with arquivo_temporario.open("w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)
    arquivo_temporario.replace(ARQUIVO_DADOS)


def carregar_dados():
    """Carrega o JSON ou cria um banco vazio na primeira execução."""
    if not ARQUIVO_DADOS.exists():
        dados = {
            "usuarios": [],
            "aparelhos": [],
            "usos": [],
            "contas": [],
        }
        salvar_dados(dados)
        return dados

    try:
        with ARQUIVO_DADOS.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except json.JSONDecodeError as erro:
        raise ValueError(
            f"O arquivo {ARQUIVO_DADOS.name} contém JSON inválido. "
            "Faça uma cópia do arquivo antes de tentar corrigi-lo."
        ) from erro

    if not isinstance(dados, dict):
        raise ValueError("O banco JSON precisa conter um objeto na raiz.")

    for chave in ESTRUTURA_INICIAL:
        if chave not in dados or not isinstance(dados[chave], list):
            dados[chave] = []
    return dados


def ordenar_por_chave(lista, chave):
    """Ordenação por inserção (Insertion Sort), implementada manualmente."""
    resultado = lista.copy()
    for i in range(1, len(resultado)):
        atual = resultado[i]
        chave_atual = chave(atual)
        j = i - 1
        while j >= 0 and chave(resultado[j]) > chave_atual:
            resultado[j + 1] = resultado[j]
            j -= 1
        resultado[j + 1] = atual
    return resultado


def busca_binaria_por_id(lista, identificador):
    """Busca binária por ID. A lista é ordenada manualmente antes da busca."""
    ordenada = ordenar_por_chave(lista, lambda item: int(item["id"]))
    esquerda = 0
    direita = len(ordenada) - 1

    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        id_meio = int(ordenada[meio]["id"])

        if id_meio == identificador:
            return ordenada[meio]
        if id_meio < identificador:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return None


def proximo_id(lista):
    """Calcula o próximo ID sem depender de max() ou de ordenação embutida."""
    maior = 0
    for item in lista:
        identificador = int(item.get("id", 0))
        if identificador > maior:
            maior = identificador
    return maior + 1


def ler_texto(mensagem):
    while True:
        valor = input(mensagem).strip()
        if valor:
            return valor
        print("Digite um valor que não esteja vazio.")


def ler_decimal(mensagem, minimo=None, maximo=None, permitir_virgula=True):
    """Lê um número decimal e aceita vírgula como separador decimal."""
    while True:
        texto = input(mensagem).strip()
        if permitir_virgula:
            texto = texto.replace(",", ".")
        try:
            valor = Decimal(texto)
            if not valor.is_finite():
                raise InvalidOperation
            if minimo is not None and valor < minimo:
                print(f"O valor deve ser maior ou igual a {minimo}.")
                continue
            if maximo is not None and valor > maximo:
                print(f"O valor deve ser menor ou igual a {maximo}.")
                continue
            return valor
        except (InvalidOperation, ValueError):
            print("Número inválido. Exemplo de formato válido: 12,5")


def ler_inteiro(mensagem, minimo=1):
    while True:
        texto = input(mensagem).strip()
        try:
            valor = int(texto)
            if valor < minimo:
                print(f"Digite um número inteiro maior ou igual a {minimo}.")
                continue
            return valor
        except ValueError:
            print("Digite um número inteiro válido.")


def ler_data(mensagem="Data do uso (AAAA-MM-DD; Enter = hoje): "):
    while True:
        texto = input(mensagem).strip()
        if not texto:
            return date.today().isoformat()
        try:
            return date.fromisoformat(texto).isoformat()
        except ValueError:
            print("Data inválida. Use o formato AAAA-MM-DD, por exemplo 2026-10-27.")


def ler_mes(mensagem="Mês (AAAA-MM; Enter = mês atual): "):
    mes_atual = date.today().strftime("%Y-%m")
    while True:
        texto = input(mensagem).strip()
        if not texto:
            return mes_atual
        try:
            datetime.strptime(texto, "%Y-%m")
            return texto
        except ValueError:
            print("Mês inválido. Use o formato AAAA-MM, por exemplo 2026-10.")


def decimal_json(valor):
    """Converte Decimal para número JSON sem gravar objetos Decimal."""
    return float(valor)


def dinheiro(valor):
    valor = valor.quantize(CENTAVO, rounding=ROUND_HALF_UP)
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def numero_br(valor, casas=3):
    formato = f"{{:,.{casas}f}}".format(float(valor))
    return formato.replace(",", "X").replace(".", ",").replace("X", ".")


def obter_usuario(dados, identificador):
    return busca_binaria_por_id(dados["usuarios"], identificador)


def obter_aparelho(dados, identificador):
    return busca_binaria_por_id(dados["aparelhos"], identificador)


def cadastrar_usuario(dados):
    print("\n=== CADASTRAR USUÁRIO ===")
    nome = ler_texto("Nome do usuário: ")
    nome_normalizado = nome.casefold()
    for usuario in dados["usuarios"]:
        if usuario["nome"].casefold() == nome_normalizado:
            print("Já existe um usuário com esse nome.")
            return

    usuario = {"id": proximo_id(dados["usuarios"]), "nome": nome}
    dados["usuarios"].append(usuario)
    salvar_dados(dados)
    print(f"Usuário cadastrado com sucesso! ID: {usuario['id']}")


def listar_usuarios(dados):
    print("\n=== USUÁRIOS CADASTRADOS ===")
    if not dados["usuarios"]:
        print("Nenhum usuário cadastrado.")
        return
    usuarios = ordenar_por_chave(dados["usuarios"], lambda item: item["nome"].casefold())
    for usuario in usuarios:
        print(f"ID {usuario['id']:>3} | {usuario['nome']}")


def cadastrar_aparelho(dados):
    print("\n=== CADASTRAR APARELHO ===")
    nome = ler_texto("Nome do aparelho: ")
    nome_normalizado = nome.casefold()
    for aparelho in dados["aparelhos"]:
        if aparelho["nome"].casefold() == nome_normalizado:
            print("Já existe um aparelho com esse nome.")
            return

    potencia = ler_decimal("Potência do aparelho em watts (W): ", minimo=Decimal("0.001"))
    aparelho = {
        "id": proximo_id(dados["aparelhos"]),
        "nome": nome,
        "potencia_w": decimal_json(potencia),
    }
    dados["aparelhos"].append(aparelho)
    salvar_dados(dados)
    print(f"Aparelho cadastrado com sucesso! ID: {aparelho['id']}")


def listar_aparelhos(dados):
    print("\n=== APARELHOS CADASTRADOS ===")
    if not dados["aparelhos"]:
        print("Nenhum aparelho cadastrado.")
        return
    aparelhos = ordenar_por_chave(dados["aparelhos"], lambda item: item["nome"].casefold())
    print(f"{'ID':<5} {'APARELHO':<28} {'POTÊNCIA':>14}")
    print("-" * 51)
    for aparelho in aparelhos:
        print(f"{aparelho['id']:<5} {aparelho['nome']:<28} {numero_br(aparelho['potencia_w'], 2):>10} W")


def registrar_uso(dados):
    print("\n=== REGISTRAR USO DE APARELHO ===")
    if not dados["usuarios"]:
        print("Cadastre pelo menos um usuário antes de registrar usos.")
        return
    if not dados["aparelhos"]:
        print("Cadastre pelo menos um aparelho antes de registrar usos.")
        return

    listar_usuarios(dados)
    id_usuario = ler_inteiro("ID do usuário: ")
    usuario = obter_usuario(dados, id_usuario)
    if usuario is None:
        print("Usuário não encontrado (busca binária por ID).")
        return

    listar_aparelhos(dados)
    id_aparelho = ler_inteiro("ID do aparelho: ")
    aparelho = obter_aparelho(dados, id_aparelho)
    if aparelho is None:
        print("Aparelho não encontrado (busca binária por ID).")
        return

    data_uso = ler_data()
    horas = ler_decimal(
        "Tempo de uso naquele dia, em horas (ex.: 1,5): ",
        minimo=Decimal("0.001"),
        maximo=Decimal("24"),
    )
    potencia_w = Decimal(str(aparelho["potencia_w"]))
    consumo_kwh = (potencia_w * horas) / Decimal("1000")

    uso = {
        "id": proximo_id(dados["usos"]),
        "usuario_id": usuario["id"],
        "aparelho_id": aparelho["id"],
        "data": data_uso,
        "horas": decimal_json(horas),
        "potencia_w": decimal_json(potencia_w),
        "consumo_kwh": decimal_json(consumo_kwh),
    }
    dados["usos"].append(uso)
    salvar_dados(dados)
    print(
        f"Uso registrado: {usuario['nome']} utilizou {aparelho['nome']} por "
        f"{numero_br(horas, 2)} h, consumindo aproximadamente "
        f"{numero_br(consumo_kwh, 4)} kWh."
    )


def consumo_por_usuario_no_mes(dados, mes):
    consumos = {}
    for usuario in dados["usuarios"]:
        consumos[int(usuario["id"])] = Decimal("0")
    for uso in dados["usos"]:
        if uso.get("data", "").startswith(mes + "-"):
            usuario_id = int(uso["usuario_id"])
            if usuario_id in consumos:
                consumos[usuario_id] += Decimal(str(uso.get("consumo_kwh", 0)))
    return consumos


def consultar_consumo_mensal(dados):
    print("\n=== CONSUMO MENSAL ===")
    if not dados["usuarios"]:
        print("Nenhum usuário cadastrado.")
        return
    mes = ler_mes()
    consumos = consumo_por_usuario_no_mes(dados, mes)
    total = Decimal("0")
    print(f"\nConsumo por usuário em {mes}:")
    print(f"{'USUÁRIO':<28} {'CONSUMO':>15}")
    print("-" * 45)
    usuarios = ordenar_por_chave(dados["usuarios"], lambda item: item["nome"].casefold())
    for usuario in usuarios:
        consumo = consumos[int(usuario["id"])]
        total += consumo
        print(f"{usuario['nome']:<28} {numero_br(consumo, 4):>11} kWh")
    print("-" * 45)
    print(f"{'TOTAL REGISTRADO':<28} {numero_br(total, 4):>11} kWh")

    # Resumo complementar por aparelho, também limitado ao mês consultado.
    por_aparelho = {}
    for aparelho in dados["aparelhos"]:
        por_aparelho[int(aparelho["id"])] = Decimal("0")
    for uso in dados["usos"]:
        if uso.get("data", "").startswith(mes + "-"):
            aparelho_id = int(uso["aparelho_id"])
            if aparelho_id in por_aparelho:
                por_aparelho[aparelho_id] += Decimal(str(uso.get("consumo_kwh", 0)))
    if dados["aparelhos"]:
        print("\nConsumo por aparelho:")
        aparelhos = ordenar_por_chave(dados["aparelhos"], lambda item: item["nome"].casefold())
        for aparelho in aparelhos:
            consumo = por_aparelho[int(aparelho["id"])]
            if consumo > 0:
                print(f"  {aparelho['nome']}: {numero_br(consumo, 4)} kWh")


def distribuir_centavos_igualmente(valor, quantidade):
    """Distribui valor em centavos, sem perder nem criar centavos."""
    valor = valor.quantize(CENTAVO, rounding=ROUND_HALF_UP)
    if quantidade <= 0:
        return []
    centavos = int((valor * 100).to_integral_value(rounding=ROUND_HALF_UP))
    base, extras = divmod(centavos, quantidade)
    partes = []
    for indice in range(quantidade):
        partes.append(Decimal(base + (1 if indice < extras else 0)) / Decimal("100"))
    return partes


def ajustar_valores_para_total(valores, total_desejado):
    """Ajusta diferenças de arredondamento em centavos para bater com o total."""
    if not valores:
        return valores
    ajustados = [valor.quantize(CENTAVO, rounding=ROUND_HALF_UP) for valor in valores]
    total_desejado = total_desejado.quantize(CENTAVO, rounding=ROUND_HALF_UP)
    soma = sum(ajustados, Decimal("0.00"))
    diferenca_centavos = int(((total_desejado - soma) * 100).to_integral_value(rounding=ROUND_HALF_UP))

    indice = 0
    while diferenca_centavos > 0:
        ajustados[indice % len(ajustados)] += CENTAVO
        diferenca_centavos -= 1
        indice += 1

    while diferenca_centavos < 0:
        encontrou = False
        indice = len(ajustados) - 1
        while indice >= 0:
            if ajustados[indice] >= CENTAVO:
                ajustados[indice] -= CENTAVO
                diferenca_centavos += 1
                encontrou = True
                break
            indice -= 1
        if not encontrou:
            break
    return ajustados


def fechar_conta(dados):
    print("\n=== FECHAR CONTA ===")
    if not dados["usuarios"]:
        print("Cadastre pelo menos um usuário antes de fechar a conta.")
        return

    mes = ler_mes()
    valor_total = ler_decimal("Valor total da conta (R$): ", minimo=Decimal("0"))
    valor_total = valor_total.quantize(CENTAVO, rounding=ROUND_HALF_UP)
    consumo_fatura = ler_decimal("Consumo total indicado na fatura (kWh): ", minimo=Decimal("0.001"))
    tarifa = valor_total / consumo_fatura

    consumos = consumo_por_usuario_no_mes(dados, mes)
    total_registrado = Decimal("0")
    for consumo in consumos.values():
        total_registrado += consumo

    usuarios = ordenar_por_chave(dados["usuarios"], lambda item: int(item["id"]))
    quantidade_usuarios = len(usuarios)
    detalhes = []

    if total_registrado <= consumo_fatura:
        # Cada usuário paga sua energia registrada pela tarifa média da fatura.
        valores_energia = []
        total_energia_cobrada = Decimal("0")
        for usuario in usuarios:
            consumo = consumos[int(usuario["id"])]
            valor_energia = (consumo * tarifa).quantize(CENTAVO, rounding=ROUND_HALF_UP)
            valores_energia.append(valor_energia)
            total_energia_cobrada += valor_energia

        if total_energia_cobrada > valor_total:
            # Pode ocorrer apenas por arredondar separadamente vários usuários.
            valores_energia = ajustar_valores_para_total(valores_energia, valor_total)
            total_energia_cobrada = sum(valores_energia, Decimal("0.00"))
        restante = (valor_total - total_energia_cobrada).quantize(CENTAVO, rounding=ROUND_HALF_UP)
        partes_restante = distribuir_centavos_igualmente(restante, quantidade_usuarios)
        for indice, usuario in enumerate(usuarios):
            consumo = consumos[int(usuario["id"])]
            valor_energia = valores_energia[indice]
            cota_restante = partes_restante[indice]
            total_usuario = (valor_energia + cota_restante).quantize(CENTAVO)
            detalhes.append({
                "usuario_id": int(usuario["id"]),
                "nome": usuario["nome"],
                "consumo_kwh": decimal_json(consumo),
                "valor_consumo": decimal_json(valor_energia),
                "parte_restante": decimal_json(cota_restante),
                "total": decimal_json(total_usuario),
            })
        metodo = "consumo individual registrado + divisão igual do restante"
    else:
        # Os registros ultrapassam os kWh da fatura: ajusta proporcionalmente
        # para que a soma cobrada nunca ultrapasse o valor total da conta.
        print("\nATENÇÃO: o consumo registrado dos aparelhos é maior que o consumo da fatura.")
        print("Os valores individuais serão ajustados proporcionalmente ao consumo registrado.")
        valores_energia = []
        for usuario in usuarios:
            consumo = consumos[int(usuario["id"])]
            valor_energia = (valor_total * consumo / total_registrado).quantize(
                CENTAVO, rounding=ROUND_HALF_UP
            )
            valores_energia.append(valor_energia)
        valores_energia = ajustar_valores_para_total(valores_energia, valor_total)
        for indice, usuario in enumerate(usuarios):
            consumo = consumos[int(usuario["id"])]
            valor_energia = valores_energia[indice].quantize(CENTAVO)
            detalhes.append({
                "usuario_id": int(usuario["id"]),
                "nome": usuario["nome"],
                "consumo_kwh": decimal_json(consumo),
                "valor_consumo": decimal_json(valor_energia),
                "parte_restante": 0.0,
                "total": decimal_json(valor_energia),
            })
        restante = Decimal("0.00")
        metodo = "ajuste proporcional porque os registros excedem os kWh da fatura"

    fechamento = {
        "mes": mes,
        "valor_total": decimal_json(valor_total.quantize(CENTAVO, rounding=ROUND_HALF_UP)),
        "consumo_total_kwh": decimal_json(consumo_fatura),
        "tarifa_media_kwh": decimal_json(tarifa),
        "consumo_registrado_kwh": decimal_json(total_registrado),
        "restante_dividido": decimal_json(restante),
        "metodo": metodo,
        "data_fechamento": date.today().isoformat(),
        "pagamentos": detalhes,
    }

    # Fechar novamente um mês substitui o fechamento anterior daquele mês.
    contas_novas = []
    for conta in dados["contas"]:
        if conta.get("mes") != mes:
            contas_novas.append(conta)
    contas_novas.append(fechamento)
    dados["contas"] = contas_novas
    salvar_dados(dados)

    print(f"\nConta de {mes} fechada. Tarifa média: {dinheiro(tarifa)} por kWh.")
    imprimir_detalhes_conta(fechamento)


def imprimir_detalhes_conta(conta):
    print(f"\n=== CONTA DE {conta['mes']} ===")
    print(f"Valor total da fatura: {dinheiro(Decimal(str(conta['valor_total'])))}")
    print(f"Consumo informado na fatura: {numero_br(conta['consumo_total_kwh'], 3)} kWh")
    print(f"Consumo registrado pelos usuários: {numero_br(conta['consumo_registrado_kwh'], 3)} kWh")
    print(f"Valor restante dividido: {dinheiro(Decimal(str(conta['restante_dividido'])))}")
    print("\nDetalhamento por usuário:")
    print(f"{'USUÁRIO':<22} {'KWH':>10} {'ENERGIA':>13} {'RESTANTE':>13} {'TOTAL':>13}")
    print("-" * 74)
    soma_total = Decimal("0")
    for item in conta["pagamentos"]:
        valor_energia = Decimal(str(item["valor_consumo"]))
        parte_restante = Decimal(str(item["parte_restante"]))
        total = Decimal(str(item["total"]))
        soma_total += total
        print(
            f"{item['nome'][:22]:<22} {numero_br(item['consumo_kwh'], 3):>10} "
            f"{dinheiro(valor_energia):>13} {dinheiro(parte_restante):>13} {dinheiro(total):>13}"
        )
    print("-" * 74)
    print(f"Soma dos pagamentos: {dinheiro(soma_total)}")
    print(f"Critério: {conta.get('metodo', 'não informado')}.")


def consultar_conta(dados):
    print("\n=== CONSULTAR CONTA ===")
    if not dados["contas"]:
        print("Nenhuma conta foi fechada ainda.")
        return
    mes = ler_mes()
    for conta in dados["contas"]:
        if conta.get("mes") == mes:
            imprimir_detalhes_conta(conta)
            return
    print(f"Não há uma conta fechada para {mes}.")
    print("Use a opção 'Fechar conta' para registrar a fatura desse mês.")


def exibir_menu():
    print("\n" + "=" * 48)
    print("       CONTROLE DE CONSUMO DE ENERGIA")
    print("=" * 48)
    print("1. Cadastrar usuário")
    print("2. Cadastrar aparelho (potência em W)")
    print("3. Listar aparelhos cadastrados")
    print("4. Registrar uso de aparelho")
    print("5. Consultar consumo mensal")
    print("6. Fechar conta")
    print("7. Consultar conta")
    print("8. Listar usuários")
    print("0. Sair")
    print("-" * 48)


def main():
    try:
        dados = carregar_dados()
    except (OSError, ValueError) as erro:
        print(f"Não foi possível carregar o banco de dados: {erro}")
        return

    while True:
        exibir_menu()
        opcao = input("Escolha uma opção: ").strip()
        try:
            if opcao == "1":
                cadastrar_usuario(dados)
            elif opcao == "2":
                cadastrar_aparelho(dados)
            elif opcao == "3":
                listar_aparelhos(dados)
            elif opcao == "4":
                registrar_uso(dados)
            elif opcao == "5":
                consultar_consumo_mensal(dados)
            elif opcao == "6":
                fechar_conta(dados)
            elif opcao == "7":
                consultar_conta(dados)
            elif opcao == "8":
                listar_usuarios(dados)
            elif opcao == "0":
                print("Dados salvos. Programa encerrado.")
                break
            else:
                print("Opção inválida. Escolha uma opção do menu.")
        except (OSError, ValueError, KeyError, TypeError) as erro:
            print(f"Ocorreu um erro ao executar a operação: {erro}")
        input("\nPressione Enter para voltar ao menu...")


if __name__ == "__main__":
    main()
