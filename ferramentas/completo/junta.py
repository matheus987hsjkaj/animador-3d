#!/usr/bin/env python3
"""Coloca os 5 sons e o meta.json do alvo dentro do .glb e gera a prévia .html.

Uso: python3 ferramentas/completo/junta.py monstro.glb pasta_dos_sons meta.json pasta_de_saida [Nome]

Cria pasta_de_saida/monstro.glb e pasta_de_saida/monstro.html. Só usa a biblioteca padrão.
Malha, esqueleto, animações e texturas não mudam: os bytes que já existiam são copiados e os
sons entram depois deles. O formato está em FORMATO.md. Tem que sair sem FALHOU.
"""
import base64, html, json, struct, sys
from pathlib import Path

CLIPES_COM_SOM = ["Summon", "Attack", "Defense", "Damage", "Destroy"]
CLIPES = CLIPES_COM_SOM + ["Idle", "Defense_Idle"]
CHAVE = "monstro"
TIPOS = {".mp3": "audio/mpeg", ".wav": "audio/wav"}


def falhou(texto):
    sys.exit("FALHOU: " + texto)


def ler(dados):
    """Separa um .glb em (json, bloco binário)."""
    magia, versao, total = struct.unpack_from("<4sII", dados)
    if magia != b"glTF" or versao != 2 or total != len(dados):
        falhou("não é um .glb 2.0 inteiro")
    n, tipo = struct.unpack_from("<I4s", dados, 12)
    if tipo != b"JSON":
        falhou("o primeiro bloco do .glb não é JSON")
    doc = json.loads(dados[20:20 + n])
    m, tipo = struct.unpack_from("<I4s", dados, 20 + n)
    if tipo != b"BIN\0" or 28 + n + m != total:
        falhou("esperava um único bloco binário no .glb")
    return doc, dados[28 + n:]


def escrever(doc, binario):
    texto = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    texto += b" " * (-len(texto) % 4)
    binario += b"\0" * (-len(binario) % 4)
    total = 28 + len(texto) + len(binario)
    return (struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<I4s", len(texto), b"JSON") + texto
            + struct.pack("<I4s", len(binario), b"BIN\0") + binario)


def achar_som(pasta, clipe):
    achados = [pasta / (clipe + ext) for ext in TIPOS if (pasta / (clipe + ext)).is_file()]
    if len(achados) != 1:
        falhou(f"esperava um som {clipe}.mp3 ou {clipe}.wav em {pasta}, achei {len(achados)}")
    dados = achados[0].read_bytes()
    mp3 = dados[:3] == b"ID3" or (len(dados) > 1 and dados[0] == 0xFF and dados[1] & 0xE0 == 0xE0)
    if not (mp3 if achados[0].suffix == ".mp3" else dados[:4] == b"RIFF" and dados[8:12] == b"WAVE"):
        falhou(f"{achados[0].name} não é um {achados[0].suffix} de verdade")
    return dados, TIPOS[achados[0].suffix]


def conferir_alvo(doc, meta):
    for campo in ("fps", "target", "yaw", "weights"):
        if campo not in meta:
            falhou(f"meta.json sem o campo {campo}")
    nomes = {n.get("name") for n in doc["nodes"]}
    usados = set(meta["weights"]) | set(meta.get("feixes", {})) | set(meta.get("chao", [])) | set(meta.get("orient", []))
    if usados - nomes:
        falhou("ossos do meta.json que não existem no .glb: " + ", ".join(sorted(usados - nomes)))
    ataque = next(a for a in doc["animations"] if a["name"] == "Attack")
    duracao = max(doc["accessors"][s["input"]]["max"][0] for s in ataque["samplers"])
    if abs(duracao * meta["fps"] - (len(meta["yaw"]) - 1)) > 1:
        falhou(f"meta.json tem {len(meta['yaw'])} quadros, e o Attack tem {duracao * meta['fps'] + 1:.0f}")


def juntar(dados, pasta_sons, meta):
    doc, binario = ler(dados)
    if CHAVE in doc.get("extras", {}):
        falhou("este .glb já está completo; use o .glb original")
    faltam = set(CLIPES) - {a.get("name") for a in doc.get("animations", [])}
    if faltam:
        falhou("clipes que faltam no .glb: " + ", ".join(sorted(faltam)))
    conferir_alvo(doc, meta)
    sons = {}
    for clipe in CLIPES_COM_SOM:
        som, tipo = achar_som(pasta_sons, clipe)
        binario += b"\0" * (-len(binario) % 4)
        sons[clipe] = {"bufferView": len(doc["bufferViews"]), "mimeType": tipo}
        doc["bufferViews"].append({"buffer": 0, "byteOffset": len(binario), "byteLength": len(som), "name": "som_" + clipe})
        binario += som
    doc["buffers"][0]["byteLength"] = len(binario)
    doc.setdefault("extras", {})[CHAVE] = {"versao": 1, "sons": sons, "alvo": meta}
    return escrever(doc, binario)


def conferir(antes, depois, pasta_sons, meta):
    """Relê o resultado e compara com as entradas."""
    a, bin_a = ler(antes)
    d, bin_d = ler(depois)
    fim = a["buffers"][0]["byteLength"]
    if bin_d[:fim] != bin_a[:fim]:
        falhou("os dados originais do .glb mudaram")
    extra = d["extras"].pop(CHAVE)
    if not d["extras"] and "extras" not in a:
        del d["extras"]
    for clipe, som in extra["sons"].items():
        v = d["bufferViews"][som["bufferView"]]
        if bin_d[v["byteOffset"]:v["byteOffset"] + v["byteLength"]] != achar_som(pasta_sons, clipe)[0]:
            falhou(f"o som {clipe} não ficou igual ao arquivo")
    if extra["alvo"] != meta:
        falhou("o alvo não ficou igual ao meta.json")
    d["bufferViews"] = d["bufferViews"][:len(a["bufferViews"])]
    d["buffers"][0]["byteLength"] = fim
    if d != a:
        falhou("algo além dos sons e do alvo mudou no .glb")


def main():
    if len(sys.argv) not in (5, 6):
        sys.exit(__doc__)
    glb, sons, arq_meta, saida = map(Path, sys.argv[1:5])
    nome = sys.argv[5] if len(sys.argv) == 6 else glb.stem
    destino = saida / glb.name
    if destino.resolve() == glb.resolve():
        falhou("a pasta de saída não pode ser a do .glb original")
    antes, meta = glb.read_bytes(), json.loads(arq_meta.read_text(encoding="utf-8"))
    depois = juntar(antes, sons, meta)
    conferir(antes, depois, sons, meta)
    pagina = (Path(__file__).parent / "previa_modelo.html").read_text(encoding="utf-8")
    pagina = pagina.replace("__NOME__", html.escape(nome)).replace("__GLB__", base64.b64encode(depois).decode())
    saida.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(depois)
    destino.with_suffix(".html").write_text(pagina, encoding="utf-8")
    print(f"ok: {destino} ({len(depois) / 1e6:.1f} MB), 7 clipes, {len(CLIPES_COM_SOM)} sons e alvo; prévia ao lado")


if __name__ == "__main__":
    main()
