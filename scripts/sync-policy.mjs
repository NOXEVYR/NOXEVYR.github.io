// A GitHub-only entry keeps its source record but never enters the site or its release refresh.
export function listedProjects(projects) {
  return projects.filter(project => project.listed !== false);
}

// Pending and explicitly manual releases must not infer a source repository.
export async function syncPublishedProjects(projects, sync) {
  return Promise.all(listedProjects(projects).filter(project => project.pending !== true && project.releaseSync !== 'manual').map(sync));
}
