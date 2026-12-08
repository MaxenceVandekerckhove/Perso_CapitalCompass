document.addEventListener("DOMContentLoaded", () => {
    const bouton = document.getElementById("bouton-graphiques");
    const zone = document.getElementById("zone-graphiques");
    const source = document.getElementById("donnees-assurance-vie");
    if (!bouton || !zone || !source) return;

    const donnees = JSON.parse(source.textContent);
    const euro = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" });
    const pourcent = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 1 });
    const cle = "graphiques-assurance-vie";
    let crees = false;

    function creerGraphiques() {
        if (crees || typeof Chart === "undefined") return;
        crees = true;

        const types = donnees.types;
        const lignes = donnees.lignes;

        new Chart(document.getElementById("canevas-types"), {
            type: "doughnut",
            data: {
                labels: types.map((t) => t.libelle),
                datasets: [{
                    data: types.map((t) => t.actuel),
                    backgroundColor: types.map((t) => t.couleur),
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
                                const t = types[c.dataIndex];
                                return " " + euro.format(t.actuel) + " (" + pourcent.format(t.part) + " %)";
                            },
                        },
                    },
                },
            },
        });

        new Chart(document.getElementById("canevas-benefices"), {
            type: "bar",
            data: {
                labels: lignes.map((l) => l.nom),
                datasets: [{
                    data: lignes.map((l) => l.benefices),
                    backgroundColor: lignes.map((l) => l.couleur),
                    borderRadius: 6,
                }],
            },
            options: {
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (c) => [" " + euro.format(c.parsed.y), " " + lignes[c.dataIndex].contrat],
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