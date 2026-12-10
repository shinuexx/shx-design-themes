package pl.shinuexx.themes.jetbrains;

import com.intellij.ide.AppLifecycleListener;
import com.intellij.openapi.diagnostic.Logger;
import org.jetbrains.annotations.NotNull;

import java.util.List;

/** Writes BuildInfo.summary() to idea.log when the IDE starts, so a bug report shows which build is installed. */
public final class StartupLog implements AppLifecycleListener {
    private static final Logger LOG = Logger.getInstance(StartupLog.class);

    @Override
    public void appFrameCreated(@NotNull List<String> commandLineArgs) {
        LOG.info(BuildInfo.summary());
    }
}
