import {
    RottingStatusBarDurationField,
    rottingStatusBarDurationField,
} from "@mail/js/rotting_mixin/rotting_statusbar";
import { registry } from "@web/core/registry";
import { SelectionField, selectionField } from "@web/views/fields/selection/selection_field";

/** Save the stage change immediately so server-side Voigt gates run on the user action. */
export class VoigtApplicantStageStatusBar extends RottingStatusBarDurationField {
    async selectItem(item) {
        const { name, record } = this.props;
        const previousStage = record.data[name];
        try {
            await super.selectItem(item);
            // A readonly statusbar update may already save the record. In form edit
            // mode, save here so stage selection still validates and persists at once.
            if (record.dirty) {
                await record.save();
            }
        } catch (error) {
            // A rejected gate leaves the optimistic stage value in the client record.
            // Restore the prior stage, then save that rollback. This clears the dirty
            // state left by the optimistic statusbar update without requiring a second
            // click on the form's save/discard controls. Other edits submitted with the
            // attempted transition are retained and saved with the restored stage.
            const currentStage = record.data[name];
            try {
                if (currentStage?.id !== previousStage?.id) {
                    await record.update({ [name]: previousStage || false });
                }
                if (record.dirty) {
                    await record.save();
                }
            } catch {
                // Keep the original gate error visible. If the rollback save itself
                // cannot complete (for example, a network interruption), Odoo keeps
                // the record dirty so the user can retry saving it.
            }
            throw error;
        }
    }
}

registry.category("fields").add("voigt_applicant_stage_statusbar", {
    ...rottingStatusBarDurationField,
    component: VoigtApplicantStageStatusBar,
});

/** Use a button toggler so an empty decision opens its choices on the first click. */
export class VoigtMatrixAdherenceField extends SelectionField {
    static template = "voigt_hr_recruitment.MatrixAdherenceField";
}

registry.category("fields").add("voigt_matrix_adherence", {
    ...selectionField,
    component: VoigtMatrixAdherenceField,
});
