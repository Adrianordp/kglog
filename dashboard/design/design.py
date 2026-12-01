from design.body_composition_graph import BodyCompositionGraph
from design.body_composition_section import BodyCompositionSection
from design.header_section import HeaderSection
from design.user_section import UserSection


class Design:
    def __init__(self):
        self.header_section = HeaderSection()

        self.user_section = UserSection()
        self.selected_user = self.user_section.select_user()

        self.body_composition_section = BodyCompositionSection(
            self.selected_user.id
        )
        self.bcs = self.body_composition_section.get_body_compositions(
            self.selected_user.id
        )
        self.body_composition_section.edit_last_body_composition(self.bcs)
        self.body_composition_section.add_body_composition(
            measure_date="2024-06-01", weight=70, user_id=self.selected_user.id
        )

        self.body_composition_graph = BodyCompositionGraph(self.bcs)
        self.body_composition_graph.render()
