import { initCart } from "./modules/cart.js";
import { initCatalog } from "./modules/catalog.js";
import { initCards, initHero } from "./modules/candles.js";
import { initNavbar } from "./modules/navbar.js";
import { initProduct } from "./modules/product.js";
import { initSnow } from "./modules/snow.js";
import { initTheme } from "./modules/theme.js";

document.documentElement.classList.add("js");

for (const init of [initTheme, initNavbar, initSnow, initHero, initCards, initCatalog, initProduct, initCart]) init();
