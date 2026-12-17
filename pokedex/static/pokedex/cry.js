// Plays a Pokémon cry when a button with class "cry-btn" is clicked.
// The audio URL comes from the button's data-cry attribute.
let currentCry = null;

document.addEventListener('click', function (event) {
  const btn = event.target.closest('.cry-btn');
  if (!btn || !btn.dataset.cry) return;

  if (currentCry) currentCry.pause();  // stop an earlier cry so they don't overlap
  currentCry = new Audio(btn.dataset.cry);
  currentCry.volume = 0.5;
  currentCry.play().catch(function () {
    alert('Could not play this cry in your browser.');
  });
});
