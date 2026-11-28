(() => {
  const slides = [...document.querySelectorAll(".slide")];
  const previous = document.querySelector("#previous");
  const next = document.querySelector("#next");
  const notesToggle = document.querySelector("#notes-toggle");
  let current = 0;
  let notesVisible = false;

  function showSlide(index) {
    current = Math.max(0, Math.min(slides.length - 1, index));
    slides.forEach((slide, i) => {
      slide.hidden = i !== current;
      slide.classList.toggle("active", i === current);
      const notes = slide.querySelector(".notes");
      notes.hidden = !notesVisible;
    });
    document.querySelector("#current-number").textContent = String(current + 1).padStart(2, "0");
    document.querySelector("#current-title").textContent = slides[current].dataset.title;
    previous.disabled = current === 0;
    next.disabled = current === slides.length - 1;
    document.querySelector(".slide-frame").scrollTop = 0;
    history.replaceState(null, "", `#slide-${current + 1}`);
  }

  previous.addEventListener("click", () => showSlide(current - 1));
  next.addEventListener("click", () => showSlide(current + 1));
  document.addEventListener("keydown", event => {
    if (["INPUT", "SELECT", "TEXTAREA"].includes(event.target.tagName) || event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === "ArrowRight") { event.preventDefault(); showSlide(current + 1); }
    if (event.key === "ArrowLeft") { event.preventDefault(); showSlide(current - 1); }
  });
  notesToggle.addEventListener("click", () => {
    notesVisible = !notesVisible;
    notesToggle.setAttribute("aria-pressed", String(notesVisible));
    showSlide(current);
  });
  document.querySelector("#print-button").addEventListener("click", () => window.print());
  document.querySelector("#fullscreen-toggle").addEventListener("click", async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch (error) {
      alert(`No se pudo activar la pantalla completa: ${error.message}`);
    }
  });

  async function getJson(url) {
    const response = await fetch(url);
    const contentType = response.headers.get("content-type") || "";
    if (!contentType.includes("application/json")) throw new Error(`El servidor respondió con estado ${response.status}.`);
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || `El servidor respondió con estado ${response.status}.`);
    return result;
  }

  document.querySelectorAll("[data-fragment]").forEach(button => {
    button.addEventListener("click", async () => {
      const name = button.dataset.fragment;
      const output = document.querySelector(`[data-code-output="${name}"]`);
      if (!output.hidden) { output.hidden = true; return; }
      output.hidden = false;
      output.textContent = "Leyendo el fragmento del cuaderno…";
      try {
        const result = await getJson(`/api/fragmentos/${name}`);
        output.textContent = result.code;
      } catch (error) {
        output.textContent = `Error: ${error.message}`;
      }
    });
  });

  function renderResult(container, result) {
    container.replaceChildren();
    const title = document.createElement("h4");
    title.textContent = result.title;
    const table = document.createElement("table");
    const header = document.createElement("tr");
    result.columns.forEach(column => {
      const cell = document.createElement("th");
      cell.scope = "col";
      cell.textContent = column;
      header.append(cell);
    });
    const thead = document.createElement("thead");
    thead.append(header);
    const tbody = document.createElement("tbody");
    result.rows.forEach(row => {
      const tr = document.createElement("tr");
      row.forEach(value => {
        const cell = document.createElement("td");
        cell.textContent = typeof value === "number" ? value.toLocaleString("es-BO", {maximumFractionDigits: 2}) : value;
        tr.append(cell);
      });
      tbody.append(tr);
    });
    table.append(thead, tbody);
    const note = document.createElement("p");
    note.textContent = result.note;
    container.append(title, table, note);
  }

  document.querySelectorAll("[data-demo]").forEach(button => {
    button.addEventListener("click", async () => {
      const name = button.dataset.demo;
      const output = document.querySelector(`[data-demo-output="${name}"]`);
      button.disabled = true;
      output.textContent = "Ejecutando el análisis con Python…";
      try {
        const query = name === "muestreo" ? `?margen=${encodeURIComponent(document.querySelector("#margin").value)}` : "";
        renderResult(output, await getJson(`/api/demostraciones/${name}${query}`));
      } catch (error) {
        output.replaceChildren();
        const message = document.createElement("p");
        message.className = "error";
        message.textContent = `Error: ${error.message}`;
        output.append(message);
      } finally {
        button.disabled = false;
      }
    });
  });

  const initial = /^#slide-([1-8])$/.exec(location.hash);
  showSlide(initial ? Number(initial[1]) - 1 : 0);
})();
