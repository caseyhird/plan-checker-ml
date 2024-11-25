from models.chat_model import ChatModel
from prompts import BOOL_FORMAT_PROMPT, COMMERCIAL_TO_RESIDENTIAL_ADAPTIVE_REUSE_PROMPT, IS_ADU_PROMPT, IS_DWELLING_UNIT_PROMPT, IS_GROUP_HOUSING_PROMPT
import logging
from objects import Project, ComplianceStatus
from sections.section_102 import Section102


class Section140():
    def __init__(self, project: Project):
        self.project = project

    def is_compliant(self) -> ComplianceStatus:
        # 140.a.3 check if Commercial to Residential Adaptive Reuse
        is_commercial_to_residential_adaptive_reuse = self.project.get_is_commercial_to_residential_adaptive_reuse()
        logging.info(f"Is commercial to residential adaptive reuse? {is_commercial_to_residential_adaptive_reuse}")
        
        if is_commercial_to_residential_adaptive_reuse:
            # 210.5.d.4
            # TODO: use explanations
            # TODO: refine these prompts
            meets_210_5_d_4_a, _ = self.plans_model.get_bool_with_explanation("Does this project provide an unobstructed open area that is at least as wide as the exposed exterior width of the Dwelling Unit and is no less than five feet in every horizontal dimension at each story containing the Dwelling Unit and all stories above?")
            if meets_210_5_d_4_a:
                return ComplianceStatus.COMPLIANT
            
            meets_210_5_d_4_b, _ = self.plans_model.get_bool_with_explanation("Does this project provide an unobstructed open area that is at least 5 feet wide by 15 feet long at each story containing the Dwelling Unit and all stories above?")
            if meets_210_5_d_4_b:
                return ComplianceStatus.COMPLIANT
            
            return ComplianceStatus.NOT_COMPLIANT
            
        # TODO historic building exception (140.c.1)
        # is historic (according to 307.h)
        is_historic = self.project.get_is_historic()
        logging.info(f"Is historic and not new addition to historic building? {is_historic}")
        if is_historic:
            # TODO: just say historic needs manual review for now
            return ComplianceStatus.UNKNOWN
        
        is_conversion_from_nonconforming_to_permitted_residential = self.project.get_is_conversion_from_nonconforming_to_permitted_residential()
        logging.info(f"Is conversion from nonconforming to permitted residential? {is_conversion_from_nonconforming_to_permitted_residential}")
        if is_conversion_from_nonconforming_to_permitted_residential:
            pass
            # 307.h.1.d.i check that residential use is principally permitted in this district
            # 307.h.1.d.ii 
            # use adjustments from 307.h and 329
        
        
        # is dwelling unit?
        prompt = IS_DWELLING_UNIT_PROMPT.format(project_summary=self.project.to_string(), dwelling_unit_definition=Section102().get_definition("Dwelling Unit"))
        is_dwelling_unit = self.project.get_is_dwelling_unit()
        logging.info(f"Is dwelling unit? {is_dwelling_unit}")
        if is_dwelling_unit:
            pass
            # 140.a.1
            # is adu?
            prompt = IS_ADU_PROMPT.format(project_summary=self.project.to_string())
            is_adu = self.text_model.get_bool_response(prompt)
            logging.info(f"Is ADU? {is_adu}")
        
            # if yet, modified 140.a.2, if not, 140.a.2
        
        # is group housing?
        prompt = IS_GROUP_HOUSING_PROMPT.format(project_summary=self.project.to_string(), group_housing_definition=Section102().get_definition("Group Housing"))
        is_group_housing = self.text_model.get_bool_response(prompt)
        logging.info(f"Is group housing? {is_group_housing}")
        if is_group_housing:
            pass
            # has waiver?
            # if not, 140.a.1 and 140.a.2
        
