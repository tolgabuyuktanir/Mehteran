// Docusaurus and html-webpack-plugin load html-minifier-terser, which has known security faults and no version that
// fixes them. This site never calls it: `faster: true` in docusaurus.config.js makes SWC minify the pages, and the page
// of `npm start` is not minified. So package.json gives both of them this file ("overrides").
// When Docusaurus no longer asks for html-minifier-terser: remove this folder, the dependency and the override.
exports.minify = () => {
  throw new Error("html-minifier-terser is left out of this website: keep `faster: true` in docusaurus.config.js.");
};
