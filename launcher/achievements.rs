//! No external achievement catalogue in the standalone European build.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Achievement {
    pub id: u32,
    pub title: String,
    pub description: String,
    pub points: u32,
    pub unlocked: bool,
}

pub fn load(_: &std::path::Path) -> Vec<Achievement> {
    Vec::new()
}
