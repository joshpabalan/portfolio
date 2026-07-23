const typewriter = document.querySelector("[data-typewriter]");

if (typewriter) {
  const text = typewriter.querySelector(".typewriter-text");
  const phrases = JSON.parse(typewriter.dataset.phrases || "[]");
  const reducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)",
  ).matches;

  if (text && phrases.length > 0 && !reducedMotion) {
    let phraseIndex = 0;
    let visibleText = phrases[0];
    let isDeleting = false;

    const advance = () => {
      const phrase = phrases[phraseIndex];

      if (!isDeleting && visibleText === phrase) {
        isDeleting = true;
        window.setTimeout(advance, 1550);
        return;
      }

      if (isDeleting && visibleText === "") {
        phraseIndex = (phraseIndex + 1) % phrases.length;
        isDeleting = false;
        window.setTimeout(advance, 260);
        return;
      }

      visibleText = phrase.slice(
        0,
        visibleText.length + (isDeleting ? -1 : 1),
      );
      text.textContent = visibleText;
      window.setTimeout(advance, isDeleting ? 42 : 72);
    };

    window.setTimeout(advance, 1550);
  }
}
