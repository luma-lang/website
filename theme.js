try {
  const theme = localStorage.getItem("luma-theme");
  if (theme === "light" || theme === "dark") document.documentElement.dataset.theme = theme;
} catch {
  // With storage disabled the browser follows the system theme.
}
