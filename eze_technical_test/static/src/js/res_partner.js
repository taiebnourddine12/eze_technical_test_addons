import {patch} from "@web/core/utils/patch";
import {ResPartner} from "@point_of_sale/app/models/res_partner";

patch(ResPartner.prototype, {
    getFormattedBirthdate() {
    if (!this.birthdate_date) {
        return "";
    }
    const birthdate = new Date(this.birthdate_date);

    // Odoo POS language (example: "fr_FR", "en_US")
    const lang = Intl.DateTimeFormat().resolvedOptions().locale;

    // French: dd/mm/yyyy
    if (lang.startsWith("fr")) {
        const day = String(birthdate.getDate()).padStart(2, "0");
        const month = String(birthdate.getMonth() + 1).padStart(2, "0");
        const year = birthdate.getFullYear();
        return `${day}/${month}/${year}`;
    }

    // English: mm/dd/yyyy
    if (lang.startsWith("en")) {
        const month = String(birthdate.getMonth() + 1).padStart(2, "0");
        const day = String(birthdate.getDate()).padStart(2, "0");
        const year = birthdate.getFullYear();
        return `${month}/${day}/${year}`;
    }
    return birthdate.toISOString().split("T")[0];
}

});