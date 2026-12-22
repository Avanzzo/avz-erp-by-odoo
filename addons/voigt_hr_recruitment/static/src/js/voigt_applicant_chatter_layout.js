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

/** Informa se o modelo aberto pertence a um fluxo de RH com apresentação própria. */
export function isVoigtProcessModel(resModel) {
    return VOIGT_PROCESS_MODELS.has(resModel);
}

/** Acrescenta ao formulário a identificação visual adotada nos processos de RH Voigt. */
export function voigtProcessFormClassName(resModel, className) {
    return isVoigtProcessModel(resModel)
        ? { ...className, o_voigt_process_form_view: true }
        : className;
}

/** Posiciona o histórico conforme o modelo do processo e preserva o layute aplicável. */
export function voigtProcessChatterLayout(resModel, layout) {
    if (!VOIGT_PROCESS_MODELS.has(resModel)) {
        return layout;
    }
    if (layout === "SIDE_CHATTER") {
        return "BOTTOM_CHATTER";
    }
    if (layout === "EXTERNAL_COMBO_XXL") {
        return "EXTERNAL_COMBO";
    }
    return layout;
}

patch(FormRenderer.prototype, {
    /** Mantém a prévia de anexos e ajusta a posição do histórico no formulário. */
    mailLayout(hasAttachmentContainer) {
        const layout = super.mailLayout(...arguments);
        return voigtProcessChatterLayout(this.props.record.resModel, layout);
    },
});

patch(FormController.prototype, {
    /** Identifica o formulário para receber o leiaute definido pelo processo de RH. */
    get className() {
        return voigtProcessFormClassName(this.model.root.resModel, super.className);
    },
});
