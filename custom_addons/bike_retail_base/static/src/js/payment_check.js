/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";

patch(PaymentScreen.prototype, {
    async checkBikeSerialsBeforePayment() {
        const lines = this.currentOrder.get_orderlines().map((line) => ({
            product_id: line.product_id.id,
            qty: line.qty,
            serials: line.pack_lot_ids.map((lot) => lot.lot_name || ""),
        }));
        try {
            await this.pos.data.call("pos.order", "check_bike_serials_before_payment", [
                lines, this.pos.company.id,
            ]);
            return true;
        } catch (error) {
            this.dialog.add(AlertDialog, {
                title: _t("Serial number check failed"),
                body: error.data?.message || _t("The serial numbers could not be checked. Reconnect and try again before taking payment."),
            });
            return false;
        }
    },
    async addNewPaymentLine(paymentMethod) {
        if (!(await this.checkBikeSerialsBeforePayment())) return false;
        return super.addNewPaymentLine(paymentMethod);
    },
    async sendPaymentRequest(line) {
        if (!(await this.checkBikeSerialsBeforePayment())) return;
        return super.sendPaymentRequest(line);
    },
    async validateOrder(isForceValidate) {
        if (!(await this.checkBikeSerialsBeforePayment())) return;
        return super.validateOrder(isForceValidate);
    },
});
