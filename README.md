# MEND GUY · Cervical AI

App web que **estima** a orientação da cabeça pela câmera (rotação, inclinação, flexão/extensão). Tudo roda no aparelho: nenhuma imagem é gravada ou enviada.

> Protótipo não validado. Não usar para diagnóstico ou decisão clínica.

**Usar:** https://arnurcarvalho25-dot.github.io/mend-guy-cervical/ · para instalar no Android: menu do Chrome › *Adicionar à tela inicial*. Funciona offline depois de abrir a câmera uma vez com internet.

## O que os números significam
- Ângulo da **cabeça em relação à câmera**, a partir da calibração. D/E são os lados da pessoa.
- **≥** = a pessoa passou do ponto em que a câmera ainda vê o rosto. O valor real é igual ou maior.
- Repetições com alerta de tronco em mais de 15% das amostras ficam fora da média.

## Erro medido com cabeça 3D em ângulos conhecidos (não em pessoas)
| Movimento | Real | Lido | Perde o rosto por volta de |
|---|---|---|---|
| Rotação | 30° / 45° / 55° | 28° / 39–41° / 47–50° | 65–70° |
| Flexão | 20° / 30° | 17° / 23° | 30–40° |
| Extensão | 20° / 30° / 40° | 18° / 33° / 46° | 40–50° parado; em movimento chegou a 55° |
| Inclinação | 30° / 45° | 29° / 43° | não testado acima de 45° |

Uma cabeça só, imagem estática e luz ideal. Falta comparar com goniômetro ou CROM em pessoas.

## APK
`android/` embrulha o app num WebView, com modelos e bibliotecas dentro (não usa internet). `android/build.sh` compila sem Android Studio; o começo do arquivo diz o que instalar. A chave de assinatura não fica no repositório.

## Arquivos
`index.html` (app) · `sw.js` (offline) · `head.glb` (gerado por `blender/make_head.py` a partir da malha do [MakeHuman](https://github.com/makehumancommunity/makehuman), CC0) · `test/check.mjs` (`node test/check.mjs`)
