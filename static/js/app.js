(function () {
    "use strict";

    // --- Переключение светлой и тёмной темы ---
    const toggleBtn = document.getElementById("theme-toggle");
    const root = document.documentElement;

    function setTheme(theme) {
        root.setAttribute("data-theme", theme);
        try {
            localStorage.setItem("theme", theme);
        } catch (e) {}
    }

    if (toggleBtn) {
        toggleBtn.addEventListener("click", function () {
            const current = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
            setTheme(current === "dark" ? "light" : "dark");
        });
    }

    // --- Проверка корректности даты в формате ДД.ММ.ГГГГ ---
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

    window.isValidRuDate = isValidRuDate;

    // --- Автоматическая маска ввода даты ДД.ММ.ГГГГ ---
    function formatDateDigits(raw) {
        const digits = raw.replace(/\D/g, "").slice(0, 8);
        if (digits.length <= 2) return digits;
        if (digits.length <= 4) return digits.slice(0, 2) + "." + digits.slice(2);
        return digits.slice(0, 2) + "." + digits.slice(2, 4) + "." + digits.slice(4);
    }

    const dateInputs = document.querySelectorAll(".date-input");
    dateInputs.forEach(function (input) {
        input.addEventListener("input", function () {
            const formatted = formatDateDigits(input.value);
            if (input.value !== formatted) {
                input.value = formatted;
            }
            input.setCustomValidity("");
        });

        input.addEventListener("blur", function () {
            const val = input.value.trim();
            if (!val) {
                input.setCustomValidity("");
                return;
            }
            if (!isValidRuDate(val)) {
                input.setCustomValidity("Введите дату в формате ДД.ММ.ГГГГ, например 25.12.2026.");
            } else {
                input.setCustomValidity("");
            }
        });
    });
})();
