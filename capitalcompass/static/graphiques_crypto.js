document.addEventListener("DOMContentLoaded", () => {
    const bouton = document.getElementById("bouton-graphiques");
    const zone = document.getElementById("zone-graphiques");
    const source = document.getElementById("donnees-crypto");
    if (!bouton || !zone || !source) return;

    const positions = JSON.parse(source.textContent);
    const euro = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" });
    const pourcent = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 1 });

    const VERT = "#059669";
    const ROUGE = "#dc2626";

    const cle = "graphiques-crypto";
    let crees = false;

    function creerGraphiques() {
        if (crees || typeof Chart === "undefined") return;
        crees = true;

        const noms = positions.map((p) => p.nom);
        const couleurs = positions.map((p) => p.couleur);

        new Chart(document.getElementById("canevas-repartition"), {
            type: "doughnut",
            data: {
                labels: noms,
                datasets: [{
                    data: positions.map((p) => p.actuel),
                    backgroundColor: couleurs,
                    borderColor: "#ffffff",
                    borderWidth: 2,
                }],
            },
            options: {
                maintainAspectRatio: false,
                cutout: "60%",
                plugins: {
                    legend: { position: "bottom" },
                    tooltip: {
                        callbacks: {
                            label: (c) => {
                                const p = positions[c.dataIndex];
                                return " " + euro.format(p.actuel) + " (" + pourcent.format(p.part) + " %)";
                            },
                        },
                    },
                },
            },
        });

        new Chart(document.getElementById("canevas-benefices"), {
            type: "bar",
            data: {
                labels: noms,
                datasets: [{
                    data: positions.map((p) => p.benefices),
                    backgroundColor: positions.map((p) => (p.benefices < 0 ? ROUGE : VERT)),
                    borderRadius: 6,
                }],
            },
            options: {
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (c) => [" " + euro.format(c.parsed.y), " " + positions[c.dataIndex].identifiant],
                        },
                    },
                },
                scales: { y: { ticks: { callback: (v) => euro.format(v) } } },
            },
        });
    }

    function afficher(visible) {
        zone.hidden = !visible;
        bouton.textContent = visible ? "Masquer les graphiques" : "Afficher les graphiques";
        bouton.setAttribute("aria-expanded", String(visible));
        if (visible) creerGraphiques();
        try { localStorage.setItem(cle, visible ? "1" : "0"); } catch (e) { /* stockage indisponible */ }
    }

    bouton.addEventListener("click", () => afficher(zone.hidden));

    let memorise = false;
    try { memorise = localStorage.getItem(cle) === "1"; } catch (e) { /* stockage indisponible */ }
    if (memorise) afficher(true);
});