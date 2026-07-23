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

const footerTicker = document.querySelector("[data-footer-ticker]");

if (footerTicker) {
  const track = footerTicker.querySelector(".footer-ticker-track");
  const items = Array.from(
    footerTicker.querySelectorAll(".footer-ticker-item"),
  );
  const reducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)",
  ).matches;

  if (track && items.length > 2) {
    let activeIndex = 1;
    let resetTimeout = 0;

    const setPosition = (animate = true) => {
      const activeItem = items[activeIndex];
      const offset =
        footerTicker.clientHeight / 2 -
        activeItem.clientHeight / 2 -
        activeItem.offsetTop;

      track.classList.toggle("is-jumping", !animate);
      track.style.transform = `translate3d(0, ${offset}px, 0)`;
      items.forEach((item, index) => {
        item.classList.toggle("is-active", index === activeIndex);
      });

      if (!animate) {
        window.requestAnimationFrame(() => {
          window.requestAnimationFrame(() => {
            track.classList.remove("is-jumping");
          });
        });
      }
    };

    setPosition(false);

    if (!reducedMotion) {
      window.setInterval(() => {
        activeIndex += 1;
        setPosition();

        if (activeIndex === items.length - 1) {
          resetTimeout = window.setTimeout(() => {
            activeIndex = 1;
            setPosition(false);
          }, 620);
        }
      }, 3400);

      window.addEventListener("resize", () => {
        window.clearTimeout(resetTimeout);
        setPosition(false);
      });
    }
  }
}
