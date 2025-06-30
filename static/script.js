document.addEventListener("DOMContentLoaded", function () {
    // Tüm butonlara hover animasyonu zaten CSS'te var
    // Ekstra etkileşim: tıklanınca dönüş efekti veriyoruz

    const buttons = document.querySelectorAll(".btn, .delete-btn");

    buttons.forEach(button => {
        button.addEventListener("click", () => {
            button.classList.add("clicked");
            setTimeout(() => button.classList.remove("clicked"), 300);
        });
    });

    // Ekstra stil (dönme animasyonu ekleyelim)
    const style = document.createElement("style");
    style.textContent = `
        .clicked {
            transform: scale(0.97) rotate(-1deg);
            box-shadow: 0 0 10px rgba(0, 123, 255, 0.3);
        }
    `;
    document.head.appendChild(style);
});


// Bu kod, sayfa yüklendiğinde tüm butonlara tıklama olayları ekler