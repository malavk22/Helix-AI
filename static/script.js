const searchForm = document.querySelector("[data-search-form]");
const searchButton = document.querySelector("[data-search-button]");
const loadingMessage = document.querySelector("[data-loading-message]");
const resultsSection = document.querySelector("[data-results]");

if (searchForm) {
    searchForm.addEventListener("submit", () => {
        searchButton.disabled = true;
        searchButton.textContent = "Analyzing...";
        loadingMessage.classList.add("show");
    });
}

if (resultsSection) {
    window.addEventListener("load", () => {
        resultsSection.scrollIntoView({
            behavior: "smooth",
            block: "start",
        });
    });
}
