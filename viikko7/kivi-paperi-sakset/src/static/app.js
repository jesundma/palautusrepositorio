const siirrot = [
  { value: "k", name: "Kivi", emoji: "✊" },
  { value: "p", name: "Paperi", emoji: "✋" },
  { value: "s", name: "Sakset", emoji: "✌️" },
];
const pelimuodot = {
  easy: { title: "Perustekoälyä vastaan", opponent: "Tietokone" },
  smart: { title: "Muistavaa tekoälyä vastaan", opponent: "Tietokone" },
  pvp: { title: "Kaksi pelaajaa", opponent: "Pelaaja 2" },
};

let valittuPelimuoto = "easy";
let peliId = null;
let pelitila = null;
let siirrotValittu = { player: null, opponent: null };
let odottaaVastausta = false;

const setup = document.querySelector("#setup");
const game = document.querySelector("#game");
const errorMessage = document.querySelector("#error-message");
const startButton = document.querySelector("#start-game");
const playerMoves = document.querySelector("#player-moves");
const opponentMoves = document.querySelector("#opponent-moves");
const moveNames = Object.fromEntries(siirrot.map((siirto) => [siirto.value, siirto.name]));

function luoSiirtopainikkeet(container, pelaaja) {
  container.innerHTML = siirrot.map((siirto) => `
    <button class="move-button" type="button" data-player="${pelaaja}"
      data-move="${siirto.value}" aria-pressed="false">
      <span class="move-emoji" aria-hidden="true">${siirto.emoji}</span>
      <span class="move-name">${siirto.name}</span>
    </button>
  `).join("");
}

luoSiirtopainikkeet(playerMoves, "player");
luoSiirtopainikkeet(opponentMoves, "opponent");

document.querySelectorAll(".mode-card").forEach((button) => {
  button.addEventListener("click", () => {
    valittuPelimuoto = button.dataset.mode;
    document.querySelectorAll(".mode-card").forEach((card) => {
      card.setAttribute("aria-pressed", String(card === button));
    });
  });
});

startButton.addEventListener("click", aloitaPeli);
document.querySelector("#new-game").addEventListener("click", naytaAloitus);
playerMoves.addEventListener("click", kasitteleSiirto);
opponentMoves.addEventListener("click", kasitteleSiirto);

async function aloitaPeli() {
  virhe(null);
  asetaOdotustila(true);
  try {
    const vastaus = await fetch("/api/games", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: valittuPelimuoto }),
    });
    const data = await lueVastaus(vastaus);
    peliId = data.id;
    pelitila = data.state;
    setup.hidden = true;
    game.hidden = false;
    document.querySelector("#second-player-turn").hidden = valittuPelimuoto !== "pvp";
    document.querySelector("#first-player-label").textContent =
      valittuPelimuoto === "pvp" ? "Pelaaja 1" : "Sinun siirtosi";
    document.querySelector("#player-label").textContent =
      valittuPelimuoto === "pvp" ? "Pelaaja 1" : "Sinä";
    document.querySelector("#opponent-label").textContent = pelimuodot[valittuPelimuoto].opponent;
    document.querySelector("#game-title").textContent = pelimuodot[valittuPelimuoto].title;
    nollaaValinnat();
    paivitaNakyma();
  } catch (error) {
    virhe(error.message);
  } finally {
    asetaOdotustila(false);
  }
}

async function kasitteleSiirto(event) {
  const painike = event.target.closest("button[data-move]");
  if (!painike || odottaaVastausta || !peliId || pelitila.finished) return;

  const pelaaja = painike.dataset.player;
  siirrotValittu[pelaaja] = painike.dataset.move;
  paivitaValinta(pelaaja);

  if (valittuPelimuoto === "pvp" && (!siirrotValittu.player || !siirrotValittu.opponent)) {
    document.querySelector("#turn-prompt").textContent =
      siirrotValittu.player ? "Pelaaja 2, valitse siirtosi" : "Pelaaja 1, valitse siirtosi";
    return;
  }

  await lahetaKierros();
}

function paivitaValinta(pelaaja) {
  const kontti = pelaaja === "player" ? playerMoves : opponentMoves;
  const siirto = siirrotValittu[pelaaja];
  kontti.querySelectorAll("[data-move]").forEach((painike) => {
    painike.setAttribute("aria-pressed", String(painike.dataset.move === siirto));
  });
  const nimi = siirto ? moveNames[siirto] : "";
  const tila = document.querySelector(pelaaja === "player" ? "#player-selection" : "#opponent-selection");
  tila.textContent = nimi ? `Valittu: ${nimi}` : "";
}

async function lahetaKierros() {
  virhe(null);
  asetaOdotustila(true);
  try {
    const vastaus = await fetch(`/api/games/${peliId}/moves`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        player: siirrotValittu.player,
        ...(valittuPelimuoto === "pvp" ? { opponent: siirrotValittu.opponent } : {}),
      }),
    });
    const data = await lueVastaus(vastaus);
    pelitila = data.state;
    nollaaValinnat();
    paivitaNakyma();
    naytaKierrostulos(pelitila.history[0]);
  } catch (error) {
    virhe(error.message);
  } finally {
    asetaOdotustila(false);
  }
}

function paivitaNakyma() {
  const kierrosNumero = pelitila.finished ? pelitila.rounds : pelitila.rounds + 1;
  document.querySelector("#round-number").textContent = String(kierrosNumero).padStart(2, "0");
  document.querySelector("#player-score").textContent = pelitila.score.player;
  document.querySelector("#opponent-score").textContent = pelitila.score.opponent;
  document.querySelector("#ties-score").textContent = pelitila.score.ties;
  document.querySelector("#round-count").textContent =
    `${pelitila.rounds} ${pelitila.rounds === 1 ? "kierros" : "kierrosta"}`;
  document.querySelector("#turn-prompt").textContent =
    pelitila.finished
      ? "Peli päättyi. Aloita uusi peli pelataksesi uudelleen."
      : valittuPelimuoto === "pvp" ? "Valitkaa siirtonne" : "Valitse siirtosi";

  const historia = document.querySelector("#history");
  historia.replaceChildren();
  if (pelitila.history.length === 0) {
    const tyhja = document.createElement("li");
    tyhja.className = "empty-history";
    tyhja.textContent = "Ensimmäinen kierros odottaa sinua.";
    historia.append(tyhja);
    return;
  }

  pelitila.history.slice(0, 8).forEach((kierros, indeksi) => {
    const rivi = document.createElement("li");
    rivi.className = "history-item";
    const siirrotTeksti = document.createElement("span");
    siirrotTeksti.textContent =
      `${valittuPelimuoto === "pvp" ? "Pelaaja 1" : "Sinä"}: ${moveNames[kierros.player]} · ` +
      `${pelimuodot[valittuPelimuoto].opponent}: ${moveNames[kierros.opponent]}`;
    const tulos = document.createElement("span");
    tulos.className = `history-result ${kierros.result}`;
    tulos.textContent = tulosTekstina(kierros.result);
    rivi.setAttribute("aria-label", `Kierros ${pelitila.rounds - indeksi}`);
    rivi.append(siirrotTeksti, tulos);
    historia.append(rivi);
  });
}

function naytaKierrostulos(kierros) {
  if (pelitila.finished) {
    if (pelitila.winner === "draw") {
      document.querySelector("#round-result").textContent =
        "Peli päättyi! Molemmat pelaajat hävisivät pelin.";
      return;
    }
    const voittaja = pelitila.winner === "player"
      ? document.querySelector("#player-label").textContent
      : document.querySelector("#opponent-label").textContent;
    const syy = pelitila.score.ties >= 10 ? "kymmenen tasapelin jälkeen" : "kahden voiton erolla";
    document.querySelector("#round-result").textContent =
      `Peli päättyi! ${voittaja} voitti pelin ${syy}.`;
    return;
  }

  const tekstit = {
    win: "Voitit kierroksen!",
    loss: valittuPelimuoto === "pvp" ? "Pelaaja 2 voitti kierroksen." : "Tietokone voitti kierroksen.",
    tie: "Tasapeli!",
  };
  document.querySelector("#round-result").textContent = tekstit[kierros.result];
}

function tulosTekstina(tulos) {
  return { win: "Voitto", loss: "Tappio", tie: "Tasapeli" }[tulos];
}

function nollaaValinnat() {
  siirrotValittu = { player: null, opponent: null };
  paivitaValinta("player");
  paivitaValinta("opponent");
}

function asetaOdotustila(odottaa) {
  odottaaVastausta = odottaa;
  const estetty = odottaa || Boolean(pelitila && pelitila.finished);
  document.querySelectorAll(".move-button, #start-game").forEach((painike) => {
    painike.disabled = estetty;
  });
}

function naytaAloitus() {
  peliId = null;
  pelitila = null;
  asetaOdotustila(false);
  game.hidden = true;
  setup.hidden = false;
  document.querySelector("#round-result").textContent = "";
  virhe(null);
}

function virhe(viesti) {
  errorMessage.textContent = viesti || "";
  errorMessage.hidden = !viesti;
}

async function lueVastaus(vastaus) {
  const data = await vastaus.json();
  if (!vastaus.ok) throw new Error(data.error || "Pyyntö epäonnistui.");
  return data;
}
