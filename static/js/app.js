(function () {
    "use strict";

    // --- Переключение светлой и тёмной темы ---
    const toggleBtn = document.getElementById("theme-toggle");
    const root = document.documentElement;

    if (toggleBtn) {
        toggleBtn.addEventListener("click", function () {
            const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
            root.setAttribute("data-theme", next);
            try {
                localStorage.setItem("theme", next);
            } catch (e) {}
        });
    }

    // --- Проверка и маска даты ДД.ММ.ГГГГ ---
    const STATION_RE = /^[А-Яа-яЁёA-Za-z0-9\s\-()]{2,80}$/;

    function isValidRuDate(value) {
        const match = /^(\d{2})\.(\d{2})\.(\d{4})$/.exec(value);
        if (!match) return false;
        const day = Number(match[1]);
        const month = Number(match[2]);
        const year = Number(match[3]);
        if (month < 1 || month > 12 || day < 1 || day > 31) return false;
        const dt = new Date(year, month - 1, day);
        return (
            dt.getFullYear() === year &&
            dt.getMonth() === month - 1 &&
            dt.getDate() === day
        );
    }

    function formatDateDigits(raw) {
        const d = raw.replace(/\D/g, "").slice(0, 8);
        if (d.length <= 2) return d;
        if (d.length <= 4) return d.slice(0, 2) + "." + d.slice(2);
        return d.slice(0, 2) + "." + d.slice(2, 4) + "." + d.slice(4);
    }

    document.querySelectorAll(".date-input").forEach(function (input) {
        input.addEventListener("input", function () {
            const formatted = formatDateDigits(input.value);
            if (input.value !== formatted) input.value = formatted;
            input.setCustomValidity("");
        });
        input.addEventListener("blur", function () {
            const val = input.value.trim();
            input.setCustomValidity(
                val && !isValidRuDate(val)
                    ? "Введите дату в формате ДД.ММ.ГГГГ, например 25.12.2026."
                    : ""
            );
        });
    });

    // --- Автодополнение станций (электрички и онлайн-табло) ---
    function normalizeText(str) {
        return String(str || "").toLowerCase().replace(/ё/g, "е").trim();
    }

    function initStationAutocomplete(dataElementId) {
        const dataEl = document.getElementById(dataElementId);
        if (!dataEl) return;
        const stations = JSON.parse(dataEl.textContent || "[]");

        function findMatches(query) {
            const q = normalizeText(query);
            if (!q) return [];
            const starts = [];
            const contains = [];
            stations.forEach(function (st) {
                const name = normalizeText(st.name);
                if (name.startsWith(q)) starts.push(st);
                else if (name.includes(q)) contains.push(st);
            });
            return starts.concat(contains).slice(0, 8);
        }

        document.querySelectorAll(".station-autocomplete").forEach(function (wrapper) {
            const input = wrapper.querySelector(".station-autocomplete-input");
            const list = wrapper.querySelector(".station-suggest-list");
            if (!input || !list) return;

            let matches = [];
            let activeIndex = -1;

            function closeList() {
                list.hidden = true;
                list.innerHTML = "";
                matches = [];
                activeIndex = -1;
            }

            function selectItem(idx) {
                if (idx >= 0 && idx < matches.length) {
                    input.value = matches[idx].name;
                }
                closeList();
            }

            function render(items) {
                list.innerHTML = "";
                matches = items;
                activeIndex = -1;
                if (!items.length) return closeList();

                items.forEach(function (item, idx) {
                    const btn = document.createElement("button");
                    btn.type = "button";
                    btn.className = "station-suggest-item";
                    btn.setAttribute("role", "option");

                    const nameEl = document.createElement("span");
                    nameEl.className = "station-suggest-name";
                    nameEl.textContent = item.name;
                    btn.appendChild(nameEl);

                    if (Array.isArray(item.lines) && item.lines.length) {
                        const tags = document.createElement("span");
                        tags.className = "station-suggest-tags";
                        item.lines.forEach(function (line) {
                            const badge = document.createElement("span");
                            badge.className = "mcd-badge mcd-" + line.toLowerCase();
                            badge.textContent = line;
                            tags.appendChild(badge);
                        });
                        btn.appendChild(tags);
                    }

                    btn.addEventListener("mousedown", function (e) {
                        e.preventDefault();
                        selectItem(idx);
                    });
                    list.appendChild(btn);
                });
                list.hidden = false;
            }

            function highlight() {
                list.querySelectorAll(".station-suggest-item").forEach(function (el, idx) {
                    el.classList.toggle("is-active", idx === activeIndex);
                });
            }

            input.addEventListener("input", function () {
                const val = input.value.trim();
                if (!val) return closeList();
                render(findMatches(val));
            });

            input.addEventListener("keydown", function (e) {
                if (list.hidden || !matches.length) return;
                if (e.key === "ArrowDown") {
                    e.preventDefault();
                    activeIndex = (activeIndex + 1) % matches.length;
                    highlight();
                } else if (e.key === "ArrowUp") {
                    e.preventDefault();
                    activeIndex = (activeIndex - 1 + matches.length) % matches.length;
                    highlight();
                } else if (e.key === "Enter" && activeIndex >= 0) {
                    e.preventDefault();
                    selectItem(activeIndex);
                } else if (e.key === "Escape") {
                    closeList();
                }
            });

            input.addEventListener("blur", function () {
                setTimeout(closeList, 120);
            });
        });
    }

    // --- Быстрая дата и клиентская валидация форм поиска ---
    function initSearchForm(formId, stationFields, stationErrorText) {
        const form = document.getElementById(formId);
        if (!form) return;
        const errBox = document.getElementById("client-error");
        const dateInput = form.querySelector('[name="departure_date"]');

        document.querySelectorAll("[data-quick-date]").forEach(function (btn) {
            btn.addEventListener("click", function () {
                if (!dateInput) return;
                dateInput.value = btn.getAttribute("data-quick-date");
                dateInput.setCustomValidity("");
                const filled = stationFields.every(function (name) {
                    const field = form.querySelector('[name="' + name + '"]');
                    return field && field.value.trim();
                });
                if (filled) {
                    if (typeof form.requestSubmit === "function") {
                        form.requestSubmit();
                    } else {
                        form.submit();
                    }
                }
            });
        });

        form.addEventListener("submit", function (e) {
            const stationsValid = stationFields.every(function (name) {
                const field = form.querySelector('[name="' + name + '"]');
                return field && STATION_RE.test(field.value.trim());
            });
            if (!stationsValid) {
                if (errBox) {
                    e.preventDefault();
                    errBox.textContent = stationErrorText;
                    errBox.hidden = false;
                }
                return;
            }
            if (!dateInput || !isValidRuDate(dateInput.value.trim())) {
                if (errBox) {
                    e.preventDefault();
                    errBox.textContent = "Введите корректную дату в формате ДД.ММ.ГГГГ, например 25.12.2026.";
                    errBox.hidden = false;
                }
                return;
            }
            if (errBox) {
                errBox.textContent = "";
                errBox.hidden = true;
            }
        });
    }

    window.isValidRuDate = isValidRuDate;
    window.initStationAutocomplete = initStationAutocomplete;
    window.initSearchForm = initSearchForm;
})();
