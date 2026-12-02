import {
    RottingStatusBarDurationField,
    rottingStatusBarDurationField,
} from "@mail/js/rotting_mixin/rotting_statusbar";
import { registry } from "@web/core/registry";

/** Save the stage change immediately so server-side Voigt gates run on the user action. */
export class VoigtApplicantStageStatusBar extends RottingStatusBarDurationField {
    async selectItem(item) {
        await super.selectItem(item);
        await this.props.record.save();
    }
}

registry.category("fields").add("voigt_applicant_stage_statusbar", {
    ...rottingStatusBarDurationField,
    component: VoigtApplicantStageStatusBar,
});
