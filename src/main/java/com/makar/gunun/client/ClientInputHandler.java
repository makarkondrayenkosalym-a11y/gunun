package com.makar.gunun.client;

import com.makar.gunun.Gunun;
import com.makar.gunun.network.GunActionPacket;
import com.makar.gunun.network.ModNetwork;
import com.makar.gunun.registry.ModItems;
import net.minecraft.client.Minecraft;
import net.minecraftforge.client.event.ComputeFovModifierEvent;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = Gunun.MOD_ID, value = net.minecraftforge.api.distmarker.Dist.CLIENT)
public final class ClientInputHandler {
    private ClientInputHandler() {
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }

        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.player == null) {
            return;
        }

        if (ClientKeyMappings.RELOAD.consumeClick()
                && minecraft.player.getMainHandItem().is(ModItems.GLOCK_17.get())) {
            ModNetwork.sendToServer(GunActionPacket.Action.RELOAD);
        }
    }

    @SubscribeEvent
    public static void onComputeFov(ComputeFovModifierEvent event) {
        if (event.getPlayer().isUsingItem()
                && event.getPlayer().getUseItem().is(ModItems.GLOCK_17.get())) {
            // A modest ADS zoom. The value multiplies the current FOV modifier.
            event.setNewFovModifier(event.getNewFovModifier() * 0.72F);
        }
    }

    @SubscribeEvent
    public static void onAttackInput(InputEvent.InteractionKeyMappingTriggered event) {
        if (!event.isAttack()) {
            return;
        }

        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.player != null
                && minecraft.player.getMainHandItem().is(ModItems.GLOCK_17.get())) {
            event.setCanceled(true);
            ModNetwork.sendToServer(GunActionPacket.Action.FIRE);
        }
    }
}
