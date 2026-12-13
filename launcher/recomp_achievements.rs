//! Standalone EU edition. Do not initialize a launcher integration.
#[derive(Default)]
pub(crate) struct RecompAchievements;

impl RecompAchievements {
    pub(crate) fn start(&mut self, _: u64, _: &std::path::Path) {}
    pub(crate) fn frame(&mut self, _: &crate::memory::Memory, _: u64) {}
    pub(crate) fn state_restored(&mut self) {}
    pub(crate) fn take_notifications(&mut self) -> Vec<crate::achievements::Achievement> {
        Vec::new()
    }
}
