use siliconwatch_gui::app::Application;
use slint::ComponentHandle;
fn refresh(args: impl IntoIterator<Item = String>) -> Result<Option<u64>, String> {
    let mut args = args.into_iter();
    let mut interval = 1000;
    let mut seen = false;
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "--help" | "-h" => return Ok(None),
            "--refresh-ms" if !seen => {
                seen = true;
                let v = args.next().ok_or("--refresh-ms requires a value")?;
                if v.starts_with('0') || !v.bytes().all(|b| b.is_ascii_digit()) {
                    return Err(
                        "--refresh-ms must be a canonical integer from 1000 to 60000".into(),
                    );
                }
                interval = v.parse().map_err(|_| "Invalid refresh interval")?;
                if !(1000..=60000).contains(&interval) {
                    return Err("--refresh-ms must be from 1000 to 60000".into());
                }
            }
            _ => return Err(format!("Unknown or duplicate option: {arg}")),
        }
    }
    Ok(Some(interval))
}
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1).peekable();
    if args
        .peek()
        .is_some_and(|arg| arg == "--legacy-service-timing")
    {
        args.next();
        if args.next().is_some() {
            return Err(std::io::Error::other("Unexpected migration argument").into());
        }
        use siliconwatch_gui::preferences::{Monitoring, Store, service_migration_config_path};
        use std::io::Read as _;
        let mut input = Vec::new();
        std::io::stdin()
            .take(1024 * 1024 + 1)
            .read_to_end(&mut input)?;
        if input.len() > 1024 * 1024 {
            return Err(std::io::Error::other("Manager environment exceeds 1 MiB").into());
        }
        let manager: Option<std::collections::HashMap<String, String>> =
            serde_json::from_slice(&input)?;
        let path = service_migration_config_path(
            manager
                .as_ref()
                .map(|env| env.get("XDG_CONFIG_HOME").map_or("", String::as_str)),
        )?
        .path;
        let (_, report) = Store::load(path)?;
        if report.recovery.is_some() {
            return Err(
                std::io::Error::other("Cannot migrate an unreadable or invalid profile").into(),
            );
        }
        let timing = report.preferences.monitoring;
        let defaults = Monitoring::default();
        if timing.interval_ms != defaults.interval_ms
            || timing.stale_after_ms != defaults.stale_after_ms
        {
            println!(
                "SILICONWATCH_MIGRATED_INTERVAL_MS={}\nSILICONWATCH_MIGRATED_STALE_AFTER_MS={}",
                timing.interval_ms, timing.stale_after_ms
            );
        }
        return Ok(());
    }
    let Some(interval) = refresh(args).map_err(std::io::Error::other)? else {
        println!(
            "SiliconWatch native read-only sensor client\nUsage: siliconwatch-gui [--refresh-ms 1000..60000]\nStart the daemon separately with --local-api. GUI refresh never triggers acquisition."
        );
        return Ok(());
    };
    let app = Application::new(interval)?;
    let shown = app.borrow().main.show();
    let result = shown.and_then(|()| {
        app.borrow().main.invoke_focus_table();
        slint::run_event_loop_until_quit()
    });
    app.borrow_mut().shutdown();
    result?;
    Ok(())
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn canonical_bounded_refresh() {
        assert_eq!(refresh(Vec::new()), Ok(Some(1000)));
        assert_eq!(
            refresh(["--refresh-ms".into(), "60000".into()]),
            Ok(Some(60000))
        );
        for value in ["", "01000", "+1000", "999", "60001", "1000.0"] {
            assert!(refresh(["--refresh-ms".into(), value.into()]).is_err());
        }
        assert!(
            refresh(["--refresh-ms", "1000", "--refresh-ms", "2000"].map(str::to_owned)).is_err()
        );
    }
}
