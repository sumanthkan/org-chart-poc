# TODO List

The following are the planned features and enhancements remaining for this POC:

- [ ] **Chat History Persistence**:
  - Implement a persistent storage mechanism (e.g., database table) to store chat history for each session.
  - Enable retrieval of previous chat interactions when a user returns to the application or reopens an existing session.

- [ ] **Graph Visualization Context ("Shrinkage")**:
  - Improve the visual experience when a specific sub-graph or sub-tree is requested.
  - Introduce transitions or animations that dynamically adjust the graph layout to highlight the selected hierarchy segment.

- [ ] **Color Combination Polish**:
  - Apply a refined and consistent color palette across UI components, including the chat interface and the ReactFlow / Recharts visualizations.
  - Differentiate organizational hierarchy levels (e.g., CEO, Manager, Individual Contributor) using distinct background colors.

- [ ] **Production Deployment Configuration**:
  - Prepare a `Dockerfile` for containerized deployments combining frontend builds with the python backend.
