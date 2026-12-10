import { expect, test, waitFor } from "@odoo/hoot";
import { mailModels } from "@mail/../tests/mail_test_helpers";
import { click } from "@odoo/hoot-dom";
import {
    defineModels,
    fields,
    models,
    mountView,
} from "@web/../tests/web_test_helpers";
import { VoigtApplicantStageStatusBar } from "../src/js/voigt_applicant_stage_statusbar";
import {
    voigtProcessChatterLayout,
    voigtProcessFormClassName,
} from "../src/js/voigt_applicant_chatter_layout";

class Candidate extends models.Model {
    name = fields.Char();
    stage_id = fields.Many2one({ relation: "stage" });
    voigt_matrix_adherence = fields.Selection({
        selection: [
            ["pending", "Pendente"],
            ["meets", "Atende aos requisitos avaliados"],
            ["does_not_meet", "Não atende aos requisitos avaliados"],
            ["exception", "Exceção em análise"],
        ],
    });
    assessment_ids = fields.One2many({ relation: "assessment", inverse: "candidate_id" });

    _records = [{ id: 1, name: "Candidatura de teste", stage_id: 1, voigt_matrix_adherence: false, assessment_ids: [1] }];
}

class Assessment extends models.Model {
    candidate_id = fields.Many2one({ relation: "candidate" });
    name = fields.Char();
    _records = [{ id: 1, candidate_id: 1, name: "Entrevista RH" }];
}

class Stage extends models.Model {
    name = fields.Char();
    sequence = fields.Integer();
    _records = [
        { id: 1, name: "Novo / triagem", sequence: 1 },
        { id: 2, name: "Entrevista RH", sequence: 2 },
    ];
}

defineModels({ ...mailModels, Candidate, Stage, Assessment });

test("a rejected stage gate restores the previous stage and keeps the form editable", async () => {
    const previousStage = { id: 1, display_name: "Novo / triagem" };
    const gateError = new Error("Preencha a aderência antes de avançar.");
    let saveCount = 0;
    const record = {
        fields: { stage_id: { type: "many2one" } },
        data: { stage_id: previousStage, voigt_matrix_adherence: false },
        dirty: true,
        async update(changes) {
            Object.assign(this.data, changes);
            this.dirty = true;
        },
        async save() {
            saveCount++;
            if (saveCount === 1) {
                this.data.stage_id = { id: 2, display_name: "Entrevista RH" };
                throw gateError;
            }
            this.dirty = false;
        },
    };
    const field = Object.create(VoigtApplicantStageStatusBar.prototype);
    field.props = { name: "stage_id", record };

    let rejectedError;
    try {
        await field.selectItem({ value: 2, label: "Entrevista RH" });
    } catch (error) {
        rejectedError = error;
    }

    expect(rejectedError).toBe(gateError);
    expect(record.data.stage_id).toEqual(previousStage);
    expect(record.dirty).toBe(false);
    expect(saveCount).toBe(2);
    expect(record.data.voigt_matrix_adherence).toBe(false);
    await record.update({ voigt_matrix_adherence: "meets" });
    expect(record.data.voigt_matrix_adherence).toBe("meets");
});

test("a failed rollback save does not replace the original stage gate error", async () => {
    const previousStage = { id: 1, display_name: "Novo / triagem" };
    const gateError = new Error("A avaliação de RH ainda não foi aprovada.");
    const rollbackError = new Error("Conexão indisponível.");
    let saveCount = 0;
    const record = {
        fields: { stage_id: { type: "many2one" } },
        data: { stage_id: previousStage },
        dirty: true,
        async update(changes) {
            Object.assign(this.data, changes);
            this.dirty = true;
        },
        async save() {
            saveCount++;
            if (saveCount === 1) {
                this.data.stage_id = { id: 2, display_name: "Entrevista RH" };
                throw gateError;
            }
            throw rollbackError;
        },
    };
    const field = Object.create(VoigtApplicantStageStatusBar.prototype);
    field.props = { name: "stage_id", record };

    let rejectedError;
    try {
        await field.selectItem({ value: 2, label: "Entrevista RH" });
    } catch (error) {
        rejectedError = error;
    }

    expect(rejectedError).toBe(gateError);
    expect(record.data.stage_id).toEqual(previousStage);
    expect(record.dirty).toBe(true);
    expect(saveCount).toBe(2);
});

test("an empty matrix decision opens its choices on the first click", async () => {
    await mountView({
        type: "form",
        resModel: "candidate",
        resId: 1,
        arch: /* xml */ `
            <form>
                <field name="voigt_matrix_adherence" widget="voigt_matrix_adherence" />
            </form>
        `,
    });

    await click(".o_field_widget[name='voigt_matrix_adherence'] .o_select_menu_toggler");
    await waitFor(".o_field_selection_menu");
    expect(".o_field_selection_menu").toHaveText(
        "Pendente\nAtende aos requisitos avaliados\nNão atende aos requisitos avaliados\nExceção em análise"
    );
});

test("applicant chatter stays below the form while other models keep the native layout", () => {
    expect(voigtProcessChatterLayout("hr.applicant", "SIDE_CHATTER")).toBe("BOTTOM_CHATTER");
    expect(voigtProcessChatterLayout("voigt.applicant.assessment", "SIDE_CHATTER")).toBe("BOTTOM_CHATTER");
    expect(voigtProcessChatterLayout("voigt.occupational.assessment", "SIDE_CHATTER")).toBe("BOTTOM_CHATTER");
    expect(voigtProcessChatterLayout("voigt.recruitment.request", "SIDE_CHATTER")).toBe("BOTTOM_CHATTER");
    expect(voigtProcessChatterLayout("voigt.employee.departure.request", "SIDE_CHATTER")).toBe("BOTTOM_CHATTER");
    expect(voigtProcessChatterLayout("voigt.onboarding", "SIDE_CHATTER")).toBe("BOTTOM_CHATTER");
    expect(voigtProcessChatterLayout("hr.applicant", "COMBO")).toBe("COMBO");
    expect(voigtProcessChatterLayout("hr.applicant", "EXTERNAL_COMBO_XXL")).toBe("EXTERNAL_COMBO");
    expect(voigtProcessChatterLayout("res.partner", "SIDE_CHATTER")).toBe("SIDE_CHATTER");
});

test("Voigt forms opt out of Odoo's XXL side-by-side form layout", () => {
    const nativeClasses = { o_xxl_form_view: true, h_100: true };
    expect(voigtProcessFormClassName("hr.applicant", nativeClasses)).toEqual({
        ...nativeClasses,
        o_voigt_process_form_view: true,
    });
    expect(voigtProcessFormClassName("voigt.onboarding", nativeClasses)).toEqual({
        ...nativeClasses,
        o_voigt_process_form_view: true,
    });
    expect(voigtProcessFormClassName("res.partner", nativeClasses)).toBe(nativeClasses);
});

test("assessment open and delete actions have separate columns", async () => {
    await mountView({
        type: "form",
        resModel: "candidate",
        resId: 1,
        arch: /* xml */ `
            <form>
                <field name="assessment_ids">
                    <list editable="bottom" open_form_view="1" class="o_voigt_assessment_list">
                        <field name="name" />
                    </list>
                </field>
            </form>
        `,
    });

    const openHeader = document.querySelector(".o_voigt_assessment_list th.o_list_open_form_view");
    const deleteHeader = document.querySelector(".o_voigt_assessment_list th.o_list_actions_header");
    const openCell = document.querySelector(".o_voigt_assessment_list td.o_list_record_open_form_view");
    const deleteCell = document.querySelector(".o_voigt_assessment_list td.o_list_record_remove");
    expect(Boolean(openHeader)).toBe(true);
    expect(Boolean(deleteHeader)).toBe(true);
    expect(Boolean(openCell)).toBe(true);
    expect(Boolean(deleteCell)).toBe(true);
    expect(openHeader.getBoundingClientRect().width).toBeGreaterThan(119);
    expect(deleteHeader.getBoundingClientRect().width).toBeGreaterThan(43);
    expect(openCell.getBoundingClientRect().right).toBeLessThan(deleteCell.getBoundingClientRect().left + 1);
});
