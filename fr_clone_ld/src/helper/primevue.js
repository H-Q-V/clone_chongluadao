import PrimeVue from "primevue/config";
import Button from "primevue/button";
import InputText from "primevue/inputtext";
import InputGroup from "primevue/inputgroup";

import "primevue/resources/themes/lara-light-blue/theme.css";
import "primevue/resources/primevue.min.css";
import "primeicons/primeicons.css";

export const usePrimeVue = (app) => {
  app.use(PrimeVue);
  app.component("Button", Button);
  app.component("InputText", InputText);
  app.component("InputGroup", InputGroup);
};
