// Desenho da cidade (specs/MAPA_V2.md): um SVG largo em vista 3/4, com chão visto de cima e fachadas de frente.
// Arte própria, feita de formas simples; cada lugar é um link para a tela dele.

const LARGURA = 2100, ALTURA = 680, TRACO = "#3a3547";

// ---------- formas básicas (devolvem texto SVG) ----------
const ret = (x, y, w, h, cor, extra = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${cor}" ${extra}/>`;
const borda = (l = 2) => `stroke="${TRACO}" stroke-width="${l}" stroke-linejoin="round"`;
const caixa = (x, y, w, h, cor, r = 2) => ret(x, y, w, h, cor, `rx="${r}" ${borda()}`);
const poli = (pontos, cor, extra = borda()) => `<polygon points="${pontos}" fill="${cor}" ${extra}/>`;
const circ = (x, y, r, cor, extra = "") => `<circle cx="${x}" cy="${y}" r="${r}" fill="${cor}" ${extra}/>`;
const elip = (x, y, rx, ry, cor, extra = "") => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${cor}" ${extra}/>`;
const linha = (d, cor, l = 2, extra = "") => `<path d="${d}" fill="none" stroke="${cor}" stroke-width="${l}" stroke-linecap="round" ${extra}/>`;
const letra = (x, y, t, tam, cor, extra = "") => `<text x="${x}" y="${y}" font-size="${tam}" fill="${cor}" font-weight="800" text-anchor="middle" ${extra}>${t}</text>`;
const usar = (id, x, y, escala = 1) => `<use href="#${id}" transform="translate(${x} ${y}) scale(${escala})"/>`;
const varios = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join("");
/** Sorteio com semente: a cidade sai igual em toda visita. */
function sorteio(semente) { let s = semente; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

// ---------- peças de prédio; (x, b) é o canto inferior esquerdo da fachada ----------
const sombra = (x, b, w, h) => poli(`${x + w},${b} ${x + w + 22},${b - 10} ${x + w + 22},${b - h * 0.72} ${x + w},${b - h}`, "#1d2b2b", 'opacity=".22"');
const janela = (x, y, w = 16, h = 18, cor = "#9fdcf2") => caixa(x, y, w, h, cor) + linha(`M${x + 3} ${y + h - 5} L${x + w - 5} ${y + 3}`, "#e9fbff", 2);
const janelas = (x, y, colunas, linhas, dx, dy, w, h, cor) => varios(colunas * linhas, (i) => janela(x + (i % colunas) * dx, y + Math.floor(i / colunas) * dy, w, h, cor));
const porta = (x, b, w = 24, h = 32, cor = "#7a4a2b") => caixa(x, b - h, w, h, cor) + circ(x + w - 6, b - h / 2, 2, "#ffd76a");
const portaVidro = (x, b, w = 36, h = 32) => caixa(x, b - h, w, h, "#bdeaf7") + linha(`M${x + w / 2} ${b - h} V${b}`, TRACO);
const parede = (x, b, w, h, cor) => sombra(x, b, w, h) + caixa(x, b - h, w, h, cor) + ret(x + 1, b - 7, w - 2, 6, "#00000022");
/** Telhado de duas águas visto um pouco de cima, com fileiras de telha. */
function telhado(x, y, w, h, cor, escuro) {
  return poli(`${x - 9},${y} ${x + 14},${y - h} ${x + w - 14},${y - h} ${x + w + 9},${y}`, cor)
    + varios(3, (i) => { const t = (i + 1) / 4; return linha(`M${x - 9 + 23 * t} ${y - h * t} H${x + w + 9 - 23 * t}`, escuro, 2); })
    + ret(x - 9, y - 2, w + 18, 6, escuro, `rx="2" ${borda()}`);
}
const laje = (x, y, w, h, cor, dentro) => caixa(x - 4, y - h, w + 8, h, cor, 3) + ret(x + 4, y - h + 6, w - 8, h - 12, dentro, 'rx="2"');
const toldo = (x, y, w, cor) => { const n = Math.round(w / 14), l = w / n;
  return varios(n, (i) => `<path d="M${x + i * l} ${y} h${l} v12 a${l / 2} 6 0 0 1 ${-l} 0z" fill="${i % 2 ? "#fff" : cor}" ${borda(1.5)}/>`); };
const letreiro = (x, y, w, texto, fundo, cor = "#fff", tam = 13) => caixa(x, y, w, tam + 8, fundo, 4) + letra(x + w / 2, y + tam + 2, texto, tam, cor);

// ---------- os lugares: área de toque [x, y, largura, altura], posição da placa e desenho ----------
const LUGARES = {
  forest: { area: [20, 30, 290, 260], placa: [165, 212], desenho: () =>
    poli("20,215 110,62 200,215", "#8b93a8") + poli("110,62 84,106 98,100 110,112 124,99 137,107", "#fff") + poli("110,62 200,215 128,215", "#6f7790", "")
    + poli("120,215 215,35 312,215", "#9aa2b6") + poli("215,35 186,89 202,82 215,96 230,81 244,90", "#fff") + poli("215,35 312,215 236,215", "#7b839b", "")
    + `<path d="M150 218 q22 -44 44 0z" fill="#2e2b3a" ${borda()}/>` + linha("M172 220 Q190 245 165 285", "#d9b77d", 20) + linha("M172 220 Q190 245 165 285", "#ecd3a0", 13)
    + varios(9, (i) => usar("pinheiro", 34 + i * 33 - (i % 2) * 6, 232 + (i % 3) * 12, i === 4 ? 0.01 : 1.05))
    + poli("222,262 246,226 270,262", "#e8823a") + poli("238,262 246,240 254,262", "#5a2f18", "") },
  museum: { area: [395, 70, 170, 150], placa: [480, 218], desenho: () =>
    parede(400, 208, 160, 78, "#f1e6cf") + ret(400, 200, 160, 8, "#cdbd9c", borda()) + ret(392, 206, 176, 8, "#ded0b1", borda())
    + poli("388,132 480,80 572,132", "#e6d7b6") + poli("414,126 480,90 546,126", "#c9a86a", "") + circ(480, 114, 9, "#f8e7b0", borda())
    + varios(5, (i) => i === 2 ? "" : caixa(412 + i * 32, 134, 12, 66, "#fffaf0") + ret(409 + i * 32, 132, 18, 6, "#ded0b1", borda(1.5))) + porta(466, 200, 28, 50, "#6d4630") },
  hospital: { area: [635, 45, 170, 175], placa: [720, 218], desenho: () =>
    parede(640, 208, 160, 112, "#fbfbfd") + laje(640, 98, 160, 34, "#dfe6ee", "#c5d0dc") + circ(690, 81, 13, "#e9eef4", borda()) + letra(690, 86, "H", 14, "#2f7fb5")
    + ret(641, 150, 158, 9, "#57b7a5") + janelas(652, 108, 2, 1, 26, 0, 18, 26) + janelas(744, 108, 2, 1, 26, 0, 18, 26) + janelas(652, 168, 2, 1, 26, 0, 18, 22) + janelas(744, 168, 2, 1, 26, 0, 18, 22)
    + caixa(706, 104, 30, 34, "#57b7a5", 4) + ret(717, 109, 8, 24, "#fff") + ret(709, 117, 24, 8, "#fff") + portaVidro(702, 208, 38, 38) },
  hotel: { area: [865, 15, 150, 205], placa: [940, 218], desenho: () =>
    parede(875, 208, 130, 150, "#f6c978") + laje(875, 60, 130, 28, "#c9824a", "#a9683a")
    + varios(3, (r) => varios(4, (c) => janela(886 + c * 30, 72 + r * 32, 18, 18, c === r ? "#ffe9a0" : "#9fdcf2") + ret(883 + c * 30, 91 + r * 32, 24, 5, "#a9683a", borda(1.2))))
    + toldo(912, 170, 56, "#c8413b") + portaVidro(922, 208, 36, 26) + caixa(995, 74, 20, 82, "#c8413b", 4)
    + [..."HOTEL"].map((l, i) => letra(1005, 90 + i * 15, l, 13, "#fff")).join("") },
  office: { area: [1085, 5, 140, 215], placa: [1155, 218], desenho: () =>
    parede(1095, 208, 120, 172, "#3f74a8") + laje(1095, 38, 120, 24, "#6d9cc7", "#4f7da8") + caixa(1115, 16, 30, 16, "#b9c7d4")
    + janelas(1103, 48, 5, 5, 22, 25, 17, 18, "#bfe8f7") + janela(1147, 98, 17, 18, "#ffe9a0") + janela(1125, 123, 17, 18, "#ffe9a0") + ret(1095, 174, 120, 5, "#2d567e") + portaVidro(1134, 208, 42, 30) },
  software_company: { area: [1285, 25, 150, 195], placa: [1360, 218], desenho: () =>
    parede(1295, 208, 130, 100, "#7059b8") + parede(1295, 122, 84, 52, "#8a73d1") + laje(1295, 72, 84, 20, "#b3a3e6", "#9a87d8") + laje(1379, 110, 46, 18, "#b3a3e6", "#79b56a")
    + caixa(1304, 80, 66, 34, "#1f2438", 4) + letra(1337, 103, "&lt;/&gt;", 20, "#7ff0c3") + janelas(1306, 130, 5, 1, 23, 0, 17, 24) + portaVidro(1338, 208, 44, 36) + caixa(1304, 172, 24, 26, "#c9f0ff") + caixa(1392, 172, 24, 26, "#c9f0ff") },
  ai_lab: { area: [1495, 40, 160, 180], placa: [1575, 218], desenho: () =>
    parede(1505, 208, 140, 78, "#eef3f7") + `<path d="M1530 130 a45 45 0 0 1 90 0z" fill="#7fd0dd" ${borda()}/>` + linha("M1552 128 Q1556 98 1575 86 M1598 128 Q1594 98 1575 86", "#d7f5fa", 2)
    + linha("M1575 85 V56", TRACO, 3) + circ(1575, 54, 6, "#ff6b5e", borda()) + ret(1500, 128, 150, 8, "#b7c6d3", borda())
    + caixa(1517, 146, 34, 34, "#23384d", 4) + caixa(1526, 155, 16, 16, "#7ff0c3") + varios(3, (i) => linha(`M${1529 + i * 5} 146 v-5 M${1529 + i * 5} 180 v5 M1517 ${158 + i * 5} h-5 M1551 ${158 + i * 5} h5`, "#23384d", 2))
    + janelas(1608, 150, 1, 1, 0, 0, 26, 24) + portaVidro(1562, 208, 34, 40) },
  park: { area: [385, 305, 230, 145], placa: [500, 446], desenho: () =>
    ret(385, 308, 230, 134, "#a5dd84", `rx="26" stroke="#6fae58" stroke-width="3"`) + linha("M392 420 Q450 380 500 440 M500 440 Q560 400 608 330", "#ecd3a0", 12)
    + elip(478, 354, 62, 30, "#cfae72") + elip(478, 352, 57, 26, "#5fbfe6") + linha("M446 346 h22 M480 362 h26 M470 340 h14", "#d6f3fd", 2.5)
    + elip(500, 350, 9, 5, "#fff", borda(1.5)) + circ(508, 344, 4, "#fff", borda(1.5)) + poli("511,343 517,345 511,346", "#f29b38", "")
    + usar("arvore", 410, 344, 0.9) + usar("arvore", 588, 372, 1) + usar("arvore", 565, 336, 0.8) + usar("arvore", 420, 436, 0.8)
    + caixa(540, 398, 34, 6, "#b5763a") + caixa(540, 388, 34, 6, "#b5763a") + linha("M544 404 v8 M570 404 v8", TRACO, 3) + varios(6, (i) => usar("flor", 446 + i * 14, 398 + (i % 2) * 8)) },
  // A casa é uma só, aberta como maquete: cada cômodo é um lugar.
  bedroom: { area: [662, 300, 144, 66], placa: [734, 363], desenho: () => telhado(660, 298, 292, 34, "#c8553d", "#9c3c2a") + caixa(905, 252, 20, 30, "#b7765c") + sombra(660, 442, 292, 142)
    + caixa(660, 300, 146, 71, "#c9b8ea") + ret(662, 352, 142, 18, "#a7855f") + janela(674, 310, 26, 22) + caixa(712, 330, 66, 24, "#fff", 4) + ret(730, 331, 47, 22, "#5c8fd6", 'rx="3"') + caixa(706, 318, 8, 40, "#7a4a2b") + usar("abajur", 792, 350) },
  bathroom: { area: [806, 300, 146, 66], placa: [879, 363], desenho: () =>
    caixa(806, 300, 146, 71, "#bfe9ea") + varios(6, (i) => linha(`M${830 + i * 24} 301 V352`, "#a3d6d8", 1.5)) + ret(808, 352, 142, 18, "#dfeef0")
    + `<path d="M818 330 h56 q0 26 -14 26 h-28 q-14 0 -14 -26z" fill="#fff" ${borda()}/>` + circ(832, 327, 6, "#fff") + circ(842, 324, 7, "#fff") + circ(853, 327, 5, "#fff")
    + caixa(892, 306, 20, 22, "#e9fbff", 9) + caixa(889, 336, 26, 8, "#fff", 3) + caixa(898, 344, 8, 12, "#fff") + caixa(926, 324, 16, 14, "#fff") + elip(934, 342, 11, 6, "#fff", borda()) },
  kitchen: { area: [662, 372, 144, 70], placa: [734, 437], desenho: () =>
    caixa(660, 371, 146, 71, "#ffe3a8") + ret(662, 424, 142, 17, "#c98f5a") + caixa(668, 380, 24, 48, "#dfe8ee") + linha("M668 397 h24 M687 386 v6 M687 402 v8", TRACO)
    + caixa(696, 404, 100, 24, "#e6764f") + ret(694, 400, 104, 6, "#fff3dc", borda(1.5)) + caixa(728, 408, 30, 18, "#4a4a58") + ret(733, 414, 20, 8, "#ffb347") + caixa(734, 390, 18, 10, "#8893a5") + caixa(700, 377, 26, 13, "#b5763a") + caixa(764, 377, 28, 13, "#b5763a") },
  living_room: { area: [806, 372, 146, 70], placa: [879, 437], desenho: () =>
    caixa(806, 371, 146, 71, "#f7cdb8") + ret(808, 424, 142, 17, "#a7855f") + caixa(818, 398, 60, 22, "#3f9a83", 6) + caixa(813, 406, 12, 20, "#3f9a83", 4) + caixa(871, 406, 12, 20, "#3f9a83", 4)
    + caixa(832, 378, 28, 14, "#fff6df") + poli("834,390 843,381 851,390", "#6fae58", "") + caixa(900, 388, 42, 26, "#23283a", 3) + ret(904, 392, 34, 18, "#6cc3ea") + caixa(904, 416, 34, 10, "#7a4a2b") },
  restaurant: { area: [1040, 300, 150, 148], placa: [1115, 446], desenho: () =>
    parede(1050, 436, 130, 76, "#fbe3c0") + telhado(1050, 360, 130, 40, "#b8452f", "#8c2f1f") + caixa(1148, 304, 16, 26, "#a9683a") + circ(1158, 294, 6, "#ffffffaa") + circ(1166, 285, 8, "#ffffff88")
    + caixa(1096, 330, 38, 24, "#fff6df", 12) + linha("M1108 336 v12 M1105 336 v5 M1111 336 v5 M1122 336 v12", TRACO, 2.5) + toldo(1058, 372, 114, "#2f8f6b") + janela(1060, 394, 30, 24, "#ffe9a0") + janela(1140, 394, 30, 24, "#ffe9a0") + porta(1102, 436, 26, 40)
    + usar("mesa", 1062, 440) + usar("mesa", 1172, 440) },
  cinema: { area: [1245, 300, 150, 148], placa: [1320, 446], desenho: () =>
    parede(1255, 436, 130, 104, "#8e2f4f") + laje(1255, 334, 130, 24, "#b94a6d", "#9c3757") + caixa(1246, 372, 148, 26, "#ffe28a", 4) + letra(1320, 391, "CINEMA", 17, "#8e2f4f")
    + varios(12, (i) => circ(1254 + i * 12, 372, 3, i % 2 ? "#fff" : "#ff8a3d", borda(1))) + caixa(1290, 338, 60, 28, "#23283a", 4) + poli("1313,343 1313,361 1329,352", "#fff", "")
    + caixa(1262, 404, 22, 28, "#5fbfe6") + caixa(1356, 404, 22, 28, "#f29b38") + circ(1273, 416, 6, "#fff") + poli("1360,428 1367,412 1374,428", "#fff", "") + portaVidro(1300, 436, 40, 34) },
  supermarket: { area: [1445, 315, 180, 133], placa: [1535, 446], desenho: () =>
    parede(1455, 436, 160, 72, "#fff4dc") + laje(1455, 368, 160, 34, "#e9b23f", "#cf952a") + letreiro(1485, 344, 100, "MERCADO", "#3b8f4a", "#fff", 14) + toldo(1455, 372, 160, "#3b8f4a")
    + caixa(1464, 394, 50, 32, "#c9f0ff") + caixa(1556, 394, 50, 32, "#c9f0ff") + varios(4, (i) => circ(1472 + i * 11, 420, 5, ["#e0483e", "#f29b38", "#7ab648", "#e0483e"][i], borda(1.2)) + circ(1564 + i * 11, 420, 5, ["#7ab648", "#8a5bb5", "#f2cf3b", "#f29b38"][i], borda(1.2))) + portaVidro(1516, 436, 38, 38) },
  classroom: { area: [385, 510, 190, 160], placa: [480, 664], desenho: () =>
    parede(395, 654, 170, 76, "#d9694f") + telhado(395, 578, 170, 30, "#6b5a7d", "#4d3f5e") + caixa(456, 546, 48, 72, "#e8836a") + poli("448,548 480,520 512,548", "#6b5a7d")
    + circ(480, 570, 12, "#fff", borda()) + linha("M480 563 v7 l5 4", TRACO) + linha("M480 520 v-18", TRACO, 3) + poli("481,502 501,508 481,514", "#ffd34d") + janelas(405, 592, 2, 1, 24, 0, 18, 24) + janelas(516, 592, 2, 1, 24, 0, 18, 24) + porta(466, 654, 28, 34, "#4d3f5e") },
  clothing_store: { area: [640, 520, 140, 150], placa: [710, 664], desenho: () =>
    parede(650, 654, 120, 84, "#f7b6c8") + laje(650, 572, 120, 26, "#e07a98", "#c9607f") + `<path d="M694 554 l10 -6 q6 6 12 0 l10 6 -5 9 -4 -2 v14 h-14 v-14 l-4 2z" fill="#fff" ${borda(1.5)}/>`
    + toldo(650, 582, 120, "#e0567f") + caixa(658, 606, 34, 36, "#e9fbff") + caixa(728, 606, 34, 36, "#e9fbff") + poli("668,612 682,612 688,638 662,638", "#8a5bb5") + poli("738,612 752,612 755,638 735,638", "#3f9a83") + porta(697, 654, 26, 40, "#fff") },
  stadium: { area: [835, 520, 230, 150], placa: [950, 664], desenho: () =>
    elip(966, 604, 114, 56, "#1d2b2b", 'opacity=".2"') + elip(950, 604, 112, 58, "#c9d2db", borda()) + elip(950, 592, 112, 56, "#e8edf2", borda()) + elip(950, 592, 96, 45, "#e07b39", borda(1.5)) + elip(950, 594, 82, 36, "#3d7fbf", borda(1.5))
    + elip(950, 597, 66, 27, "#6fc25a", borda(1.5)) + linha("M950 571 V623", "#fff", 2) + elip(950, 597, 14, 8, "none", 'stroke="#fff" stroke-width="2"')
    + varios(4, (i) => { const x = [850, 1050, 880, 1020][i], y = [560, 560, 540, 540][i]; return linha(`M${x} ${y + 20} V${y - 14}`, TRACO, 3) + caixa(x - 9, y - 24, 18, 11, "#fff6c9"); }) },
  train_station: { area: [1120, 510, 220, 160], placa: [1230, 620], desenho: () =>
    parede(1140, 612, 180, 54, "#d8a76a") + telhado(1140, 558, 180, 26, "#3d6f8e", "#2b5068") + caixa(1206, 522, 48, 40, "#e6bd85") + poli("1198,524 1230,502 1262,524", "#3d6f8e") + circ(1230, 542, 12, "#fff", borda()) + linha("M1230 535 v7 h5", TRACO)
    + varios(4, (i) => `<path d="M${1150 + i * 46 - (i > 1 ? -8 : 0)} 612 v-24 a12 12 0 0 1 24 0 v24z" fill="#6b4a35" ${borda()}/>`)
    + ret(1100, 636, 280, 34, "#a89c8c") + varios(20, (i) => ret(1104 + i * 14, 638, 6, 30, "#7a5a3f")) + linha("M1100 644 H1380 M1100 664 H1380", "#dfe5ea", 3)
    + varios(3, (i) => caixa(1140 + i * 62, 626, 58, 32, i ? "#e6eef3" : "#d9483b", 6) + janelas(1147 + i * 62, 632, 3, 1, 16, 0, 11, 11) + ret(1141 + i * 62, 648, 56, 4, "#d9483b")) },
  airport: { area: [1435, 510, 270, 160], placa: [1530, 612], desenho: () =>
    `<path d="M1450 604 v-40 q85 -34 170 0 v40z" fill="#dbe7ef" ${borda()}/>` + `<path d="M1450 564 q85 -34 170 0 l8 -8 q-93 -40 -186 0z" fill="#5b86a8" ${borda()}/>` + janelas(1460, 568, 7, 1, 22, 0, 17, 22)
    + caixa(1650, 540, 20, 64, "#eef3f7") + poli("1636,540 1642,514 1678,514 1684,540", "#8fd3ea") + caixa(1640, 508, 40, 8, "#d9483b")
    + ret(1420, 622, 300, 46, "#6d747c", `rx="6" ${borda()}`) + linha("M1434 645 H1706", "#fff", 3, 'stroke-dasharray="18 12"')
    + poli("1560,642 1532,664 1548,664 1584,644", "#b9c7d4") + `<path d="M1500 640 q4 -12 26 -12 h84 q20 0 26 10 q-6 10 -26 10 h-96 q-12 0 -14 -8z" fill="#fff" ${borda()}/>` + poli("1504,632 1492,612 1506,612 1522,629", "#d9483b") + varios(6, (i) => circ(1540 + i * 11, 636, 2.6, "#4a90b8")) },
  beach: { area: [1800, 180, 280, 330], placa: [1885, 470], desenho: () =>
    usar("palmeira", 1810, 300, 1.2) + usar("palmeira", 1850, 226, 1) + usar("palmeira", 1822, 440, 1)
    + usar("guardasol", 1890, 330) + caixa(1906, 338, 34, 14, "#f7f1e3", 4) + ret(1908, 340, 14, 10, "#5fbfe6") + usar("guardasol", 1868, 396, 0.9) + circ(1925, 392, 8, "#fff", borda(1.5)) + `<path d="M1917 392 a8 8 0 0 1 16 0z" fill="#e0483e"/>`
    + caixa(1930, 272, 110, 16, "#c89058") + varios(8, (i) => linha(`M${1940 + i * 13} 273 v14`, "#8a5a33", 1.5)) + linha("M1950 288 v12 M1990 288 v12 M2030 288 v12", "#8a5a33", 5)
    + `<path d="M1990 408 h66 l-12 18 h-42z" fill="#d9483b" ${borda()}/>` + linha("M2022 408 V356", TRACO, 3) + poli("2025,358 2025,402 2054,402", "#fff") + poli("2019,364 2019,402 1998,402", "#ffe28a")
    + `<path d="M1880 430 l4 -9 4 9 9 1 -7 6 3 9 -9 -5 -9 5 3 -9 -7 -6z" fill="#f29b38" ${borda(1.2)}/>` },
};

// ---------- chão, ruas e decoração ----------
const SIMBOLOS = `<defs>
  <pattern id="grama" width="56" height="48" patternUnits="userSpaceOnUse"><rect width="56" height="48" fill="#8fd070"/>
    <path d="M8 14 q2 -7 4 0 q2 -7 4 0 M36 34 q2 -7 4 0 q2 -7 4 0" fill="none" stroke="#74b858" stroke-width="2"/><circle cx="40" cy="10" r="1.6" fill="#b9ea9b"/><circle cx="14" cy="38" r="1.6" fill="#b9ea9b"/></pattern>
  <pattern id="calcada" width="16" height="16" patternUnits="userSpaceOnUse"><rect width="16" height="16" fill="#e9dcc3"/><path d="M0 0H16V16" fill="none" stroke="#d3c3a4" stroke-width="1.5"/></pattern>
  <g id="arvore"><ellipse cx="4" cy="2" rx="22" ry="7" fill="#1d2b2b" opacity=".22"/><rect x="-5" y="-14" width="10" height="16" rx="2" fill="#8a5a33" ${borda()}/>
    <path d="M-22 -20 a14 14 0 0 1 4 -22 a19 19 0 0 1 36 0 a14 14 0 0 1 4 22 q-22 12 -44 0z" fill="#3f9a4a" ${borda()}/><path d="M-14 -36 a14 14 0 0 1 22 -10 a16 16 0 0 0 -14 18 a10 10 0 0 1 -8 -8z" fill="#6cc25c"/><circle cx="8" cy="-26" r="3" fill="#2f7d3c"/><circle cx="-6" cy="-22" r="2.5" fill="#2f7d3c"/></g>
  <g id="pinheiro"><ellipse cx="4" cy="2" rx="18" ry="6" fill="#1d2b2b" opacity=".22"/><rect x="-4" y="-10" width="8" height="12" fill="#7a4a2b" ${borda()}/>
    <path d="M0 -58 L13 -38 H7 L18 -22 H10 L21 -6 H-21 L-10 -22 H-18 L-7 -38 H-13z" fill="#2f7d4f" ${borda()}/><path d="M0 -52 L-8 -40 H-2 L-12 -24 H-6 L-14 -10 H-6z" fill="#4fa566"/></g>
  <g id="arbusto"><ellipse cx="0" cy="0" rx="15" ry="9" fill="#4aa553" ${borda()}/><ellipse cx="-4" cy="-3" rx="6" ry="3.5" fill="#7ccb6a"/></g>
  <g id="flor"><circle r="4" fill="#ff7f9f" cy="-3"/><circle r="4" fill="#ff7f9f" cx="4"/><circle r="4" fill="#ff7f9f" cx="-4"/><circle r="4" fill="#ff7f9f" cy="4"/><circle r="2.4" fill="#ffe28a"/></g>
  <g id="abajur"><path d="M0 0V-18" stroke="${TRACO}" stroke-width="3"/><path d="M-8 -16 L-5 -28 H5 L8 -16z" fill="#ffe28a" ${borda(1.5)}/></g>
  <g id="mesa"><path d="M0 0V-26" stroke="${TRACO}" stroke-width="2.5"/><path d="M-17 -24 Q0 -44 17 -24z" fill="#f2cf3b" ${borda()}/><ellipse cy="-6" rx="11" ry="5" fill="#fff" ${borda(1.5)}/></g>
  <g id="guardasol"><path d="M0 14V-22" stroke="${TRACO}" stroke-width="3"/><path d="M-26 -14 Q0 -48 26 -14z" fill="#e0483e" ${borda()}/><path d="M-9 -14 Q0 -46 9 -14z" fill="#fff"/></g>
  <g id="palmeira"><ellipse cx="6" cy="2" rx="18" ry="5" fill="#1d2b2b" opacity=".2"/><path d="M0 0 Q-6 -24 4 -48" fill="none" stroke="${TRACO}" stroke-width="10"/><path d="M0 0 Q-6 -24 4 -48" fill="none" stroke="#b5814a" stroke-width="6"/>
    <path d="M4 -50 q-26 -16 -32 8 q16 -8 32 -4 q-14 6 -14 22 q16 -8 16 -20 q8 8 22 14 q0 -16 -18 -18 q14 -2 24 4 q-6 -22 -30 -6z" fill="#3f9a4a" ${borda()}/></g>
  <g id="poste"><path d="M0 0V-40 h10" fill="none" stroke="${TRACO}" stroke-width="3.5"/><circle cx="12" cy="-37" r="5" fill="#fff3b0" ${borda(1.5)}/></g>
  <g id="carro"><ellipse cx="2" cy="2" rx="30" ry="6" fill="#1d2b2b" opacity=".25"/><path d="M-28 -2 v-10 q0 -4 6 -4 l8 -12 h22 l10 12 q10 0 10 6 v8z" fill="currentColor" ${borda()}/><path d="M-11 -16 l5 -8 h7 v8z M4 -16 v-8 h3 l7 8z" fill="#c9f0ff" ${borda(1.2)}/><circle cx="-15" cy="-1" r="6" fill="#2e2b3a"/><circle cx="16" cy="-1" r="6" fill="#2e2b3a"/><circle cx="-15" cy="-1" r="2.4" fill="#cfd6dd"/><circle cx="16" cy="-1" r="2.4" fill="#cfd6dd"/></g>
</defs>`;

const RUAS_V = [345, 1010, 1715]; // eixo x das travessas que ligam as duas avenidas
const AVENIDAS = [248, 484];

function chao() {
  const rua = "#6d747c", faixa = "#f4f1e6";
  const verticais = RUAS_V.map((x) => ret(x - 30, 230, 60, 290, "url(#calcada)")).join("");
  const calcadas = AVENIDAS.map((y) => ret(0, y - 32, 1790, 64, "url(#calcada)")).join("");
  const asfalto = AVENIDAS.map((y) => ret(0, y - 18, 1770, 36, rua) + linha(`M6 ${y} H1764`, faixa, 3, 'stroke-dasharray="20 16"')).join("")
    + RUAS_V.map((x) => ret(x - 17, 248, 34, 236, rua) + linha(`M${x} 274 V458`, faixa, 3, 'stroke-dasharray="16 14"')).join("");
  const travessias = [620, 1235, 1450].map((x) => AVENIDAS.map((y) => varios(4, (i) => ret(x, y - 16 + i * 9, 26, 5, faixa))).join("")).join("");
  const areia = `<path d="M1770 0 H2100 V680 H1770 Q1745 560 1775 430 Q1750 260 1770 0z" fill="#f4dfa3"/><path d="M1770 0 Q1750 260 1775 430 Q1745 560 1770 680" fill="none" stroke="#e2c67d" stroke-width="5"/>`;
  const mar = `<path d="M1990 0 Q1950 120 1965 250 Q1985 380 1955 520 Q1945 600 1975 680 H2100 V0z" fill="#4fb4e0"/><path d="M1990 0 Q1950 120 1965 250 Q1985 380 1955 520 Q1945 600 1975 680" fill="none" stroke="#fff" stroke-width="9" opacity=".8"/>`
    + varios(12, (i) => linha(`M${2000 + (i * 37) % 70} ${40 + i * 54} q8 -8 16 0 q8 8 16 0`, "#a9e0f5", 3));
  return ret(0, 0, LARGURA, ALTURA, "url(#grama)") + areia + mar + verticais + calcadas + asfalto + travessias;
}

/** Árvores e arbustos nos vãos, ordenados por y para as de baixo cobrirem as de cima. */
function mata(faixas, semente) {
  const r = sorteio(semente), plantas = [];
  for (const [x, y, w, h, n, tipos] of faixas) for (let i = 0; i < n; i += 1) plantas.push([tipos[Math.floor(r() * tipos.length)], x + r() * w, y + r() * h, 0.85 + r() * 0.35]);
  return plantas.sort((a, b) => a[2] - b[2]).map(([t, x, y, e]) => usar(t, x.toFixed(0), y.toFixed(0), e.toFixed(2))).join("");
}

function lugarSvg(id, nome) {
  const { area: [x, y, w, h], placa: [px, py], desenho } = LUGARES[id];
  const largura = nome.length * 8.4 + 18;
  return `<a href="#/lugar/${id}" class="lugar" data-lugar="${id}" aria-label="${nome}">${desenho()}`
    + `<g>${ret(px - largura / 2, py - 14, largura, 23, "#2e2b3a", 'rx="7" stroke="#fff" stroke-width="2"')}${letra(px, py + 3, nome, 14.5, "#fff")}</g>`
    + `<rect class="toque" x="${x}" y="${y}" width="${w}" height="${h}" rx="10" fill="transparent"/></a>`;
}

let posicaoCidade = null; // onde o aluno parou, para voltar do lugar ao mesmo ponto

/** Tela da cidade: só esta área rola para os lados. nomes: id -> nome em português. */
function telaCidade(nomes) {
  const fundo = mata([[0, 24, 330, 30, 10, ["pinheiro"]], [570, 30, 60, 180, 6, ["arvore", "arbusto"]], [815, 40, 40, 170, 5, ["arvore"]], [1030, 40, 40, 170, 5, ["arvore", "arbusto"]],
    [1240, 60, 30, 150, 4, ["arvore"]], [1450, 60, 30, 150, 4, ["arvore"]], [1670, 40, 80, 170, 8, ["arvore", "arbusto"]], [340, 40, 40, 170, 5, ["arvore", "pinheiro"]]], 7);
  const meio = mata([[0, 335, 300, 110, 26, ["pinheiro", "pinheiro", "arvore"]], [632, 330, 14, 100, 3, ["arbusto"]], [1200, 330, 30, 105, 4, ["arvore", "arbusto"]], [1640, 330, 40, 105, 5, ["arvore"]]], 11);
  const frente = mata([[0, 545, 360, 125, 34, ["pinheiro", "arvore", "arvore"]], [590, 560, 34, 100, 4, ["arvore", "arbusto"]], [795, 560, 30, 100, 3, ["arbusto", "arvore"]], [1080, 540, 20, 60, 2, ["arbusto"]], [1385, 545, 28, 70, 3, ["arvore"]], [1722, 545, 30, 115, 5, ["arvore", "arbusto"]]], 23);
  const carros = [[440, 240, "#e0483e"], [590, 262, "#f2cf3b"], [1262, 240, "#3d7fbf"], [1600, 262, "#fff"], [560, 498, "#3f9a83"], [1130, 476, "#e8823a"], [1480, 498, "#8a5bb5"]]
    .map(([x, y, cor]) => `<g color="${cor}">${usar("carro", x, y, 0.85)}</g>`).join("");
  const postesNorte = varios(11, (i) => usar("poste", 404 + i * 124, 280)), postesSul = varios(12, (i) => usar("poste", 420 + i * 114, 520));
  const fila = (...ids) => ids.map((id) => lugarSvg(id, nomes.get(id))).join("");
  const caixaRolagem = document.createElement("div");
  caixaRolagem.className = "cidade";
  caixaRolagem.innerHTML = `<svg viewBox="0 0 ${LARGURA} ${ALTURA}" role="group" aria-label="Mapa da cidade">${SIMBOLOS}${chao()}${fundo}`
    + fila("forest", "museum", "hospital", "hotel", "office", "software_company", "ai_lab") + carros + postesNorte + meio
    + fila("park", "bedroom", "bathroom", "kitchen", "living_room", "restaurant", "cinema", "supermarket", "beach") + postesSul + frente
    + fila("classroom", "clothing_store", "stadium", "train_station", "airport") + "</svg>";
  caixaRolagem.addEventListener("scroll", () => { posicaoCidade = caixaRolagem.scrollLeft; }, { passive: true });
  // Mouse comum só tem roda vertical: ela anda pela cidade.
  caixaRolagem.addEventListener("wheel", (e) => { if (!e.deltaX) { caixaRolagem.scrollLeft += e.deltaY; e.preventDefault(); } }, { passive: false });
  requestAnimationFrame(() => { caixaRolagem.scrollLeft = posicaoCidade ?? (806 / LARGURA) * caixaRolagem.scrollWidth - caixaRolagem.clientWidth / 2; });
  return caixaRolagem;
}
