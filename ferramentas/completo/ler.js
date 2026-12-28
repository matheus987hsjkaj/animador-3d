// Lê os sons e o alvo que o junta.py guardou dentro do .glb.
// Uso: const gltf = await new GLTFLoader().loadAsync(url);
//      const { sons, alvo } = await lerMonstro(gltf);
// sons.Attack é um Blob de áudio; alvo é o meta.json, que vai direto para createAlvo(gltf.scene, alvo).
// Em um .glb antigo, sem esses dados, sons vem vazio e alvo vem null.
export async function lerMonstro(gltf) {
  const dados = gltf.userData.monstro;
  if (!dados) return { sons: {}, alvo: null };
  const sons = {};
  for (const [clipe, som] of Object.entries(dados.sons)) {
    sons[clipe] = new Blob([await gltf.parser.getDependency('bufferView', som.bufferView)], { type: som.mimeType });
  }
  return { sons, alvo: dados.alvo };
}
