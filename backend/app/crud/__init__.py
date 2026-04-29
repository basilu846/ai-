# CRUD Module
from app.crud.user import user_crud, UserCRUD
from app.crud.studio import studio_crud, StudioCRUD
from app.crud.studio_member import studio_member_crud, StudioMemberCRUD
from app.crud.project import project_crud, ProjectCRUD
from app.crud.task import task_crud, TaskCRUD
from app.crud.recruitment import recruitment_crud, RecruitmentCRUD
from app.crud.achievement import achievement_crud, AchievementCRUD
from app.crud.competition import competition_crud, CompetitionCRUD
from app.crud.attendance import attendance_crud, AttendanceCRUD
from app.crud.equipment import equipment_crud, EquipmentCRUD
from app.crud.announcement import announcement_crud, AnnouncementCRUD
from app.crud.verification import verification_crud, VerificationCRUD

__all__ = [
    "user_crud", "UserCRUD",
    "studio_crud", "StudioCRUD",
    "studio_member_crud", "StudioMemberCRUD",
    "project_crud", "ProjectCRUD",
    "task_crud", "TaskCRUD",
    "recruitment_crud", "RecruitmentCRUD",
    "achievement_crud", "AchievementCRUD",
    "competition_crud", "CompetitionCRUD",
    "attendance_crud", "AttendanceCRUD",
    "equipment_crud", "EquipmentCRUD",
    "announcement_crud", "AnnouncementCRUD",
    "verification_crud", "VerificationCRUD"
]