package com.makar.gunun.compat.tacz;

import com.makar.gunun.Gunun;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.loading.FMLPaths;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.AtomicMoveNotSupportedException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;

/**
 * Installs the embedded Gunun gun pack into TaCZ's supported external pack
 * directory. TaCZ scans <gameDir>/tacz/*.zip during resource discovery.
 *
 * The source pack is our own ZIP; its model and animation files are not copied
 * from TaCZ. The pack references TaCZ's own runtime effects and sound registry.
 */
public final class TaczPackInstaller {
    private static final String RESOURCE = "/gunun/Gunun_Glock_17_TaCZ_0.1.0.zip";
    private static final String PACK_FILE = "Gunun_Glock_17.zip";

    private TaczPackInstaller() {
    }

    public static void install() {
        if (!ModList.get().isLoaded("tacz")) {
            Gunun.LOGGER.error("TaCZ is not loaded. Gunun's Glock pack cannot be installed.");
            return;
        }

        Path gameDir = FMLPaths.GAMEDIR.get();
        Path packDirectory = gameDir.resolve("tacz");
        Path target = packDirectory.resolve(PACK_FILE);
        Path temporary = null;

        try (InputStream input = Gunun.class.getResourceAsStream(RESOURCE)) {
            if (input == null) {
                throw new IOException("Embedded gun pack resource is missing: " + RESOURCE);
            }

            byte[] packBytes = input.readAllBytes();
            if (packBytes.length < 4
                    || packBytes[0] != 'P'
                    || packBytes[1] != 'K'
                    || packBytes[2] != 3
                    || packBytes[3] != 4) {
                throw new IOException("Embedded Gunun gun pack is not a valid ZIP archive.");
            }

            Files.createDirectories(packDirectory);

            if (Files.isRegularFile(target)
                    && MessageDigest.isEqual(packBytes, Files.readAllBytes(target))) {
                Gunun.LOGGER.info("Gunun TaCZ gun pack is already up to date: {}", target);
                return;
            }

            if (Files.isRegularFile(target)) {
                backupExistingPack(gameDir, target);
            }

            temporary = Files.createTempFile(packDirectory, "Gunun_Glock_17_", ".tmp");
            Files.write(temporary, packBytes);

            try {
                Files.move(
                        temporary,
                        target,
                        StandardCopyOption.ATOMIC_MOVE,
                        StandardCopyOption.REPLACE_EXISTING
                );
            } catch (AtomicMoveNotSupportedException exception) {
                Files.move(temporary, target, StandardCopyOption.REPLACE_EXISTING);
            }

            Gunun.LOGGER.info(
                    "Installed Gunun Glock 17 TaCZ gun pack ({} bytes, SHA-256 {}) to {}",
                    packBytes.length,
                    sha256(packBytes),
                    target
            );
        } catch (IOException | NoSuchAlgorithmException exception) {
            Gunun.LOGGER.error("Could not install Gunun's TaCZ gun pack.", exception);
        } finally {
            if (temporary != null) {
                try {
                    Files.deleteIfExists(temporary);
                } catch (IOException exception) {
                    Gunun.LOGGER.warn("Could not remove temporary Gunun pack file {}", temporary, exception);
                }
            }
        }
    }

    private static void backupExistingPack(Path gameDir, Path target)
            throws IOException, NoSuchAlgorithmException {
        byte[] current = Files.readAllBytes(target);
        String currentHash = sha256(current).substring(0, 12);
        Path backupDirectory = gameDir.resolve("tacz_backup").resolve("gunun");
        Files.createDirectories(backupDirectory);

        Path backup = backupDirectory.resolve("Gunun_Glock_17_" + currentHash + ".zip");
        if (!Files.exists(backup)) {
            Files.copy(target, backup);
            Gunun.LOGGER.warn("Backed up the previous Gunun TaCZ pack to {}", backup);
        }
    }

    private static String sha256(byte[] bytes) throws NoSuchAlgorithmException {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
    }
}
