import streamlit as st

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
        body_compositions = self.body_composition_section.body_compositions

        if not body_compositions:
            st.warning(
                "No body composition data available for the selected user."
            )
            return

        self.body_composition_section.edit_last_body_composition(
            body_compositions[-1]
        )
        self.body_composition_section.add_body_composition(
            self.selected_user.id
        )

        self.body_composition_graph = BodyCompositionGraph(body_compositions)
        self.body_composition_graph.render()
