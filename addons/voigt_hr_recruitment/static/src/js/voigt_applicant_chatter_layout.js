import { patch } from "@web/core/utils/patch";
import { FormController } from "@web/views/form/form_controller";
import { FormRenderer } from "@web/views/form/form_renderer";

const VOIGT_PROCESS_MODELS = new Set([
    "hr.applicant",
    "voigt.applicant.assessment",
    "voigt.occupational.assessment",
    "voigt.recruitment.request",
    "voigt.employee.departure.request",
    "voigt.onboarding",
]);

export function isVoigtProcessModel(resModel) {
    return VOIGT_PROCESS_MODELS.has(resModel);
}

export function voigtProcessFormClassName(resModel, className) {
    return isVoigtProcessModel(resModel)
        ? { ...className, o_voigt_process_form_view: true }
        : className;
}

export function voigtProcessChatterLayout(resModel, layout) {
    if (!VOIGT_PROCESS_MODELS.has(resModel)) {
        return layout;
    }
    // Keep the native attachment preview behavior, but place applicant chatter below the form.
    if (layout === "SIDE_CHATTER") {
        return "BOTTOM_CHATTER";
    }
    if (layout === "EXTERNAL_COMBO_XXL") {
        return "EXTERNAL_COMBO";
    }
    return layout;
}

patch(FormRenderer.prototype, {
    mailLayout(hasAttachmentContainer) {
        const layout = super.mailLayout(...arguments);
        return voigtProcessChatterLayout(this.props.record.resModel, layout);
    },
});

// Odoo switches XXL forms to a horizontal flex row, which would keep the form
// and chatter side by side even when mailLayout() requests BOTTOM_CHATTER.
patch(FormController.prototype, {
    get className() {
        return voigtProcessFormClassName(this.model.root.resModel, super.className);
    },
});
