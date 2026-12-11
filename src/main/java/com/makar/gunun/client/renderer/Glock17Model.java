package com.makar.gunun.client.renderer;

import com.makar.gunun.Gunun;
import com.makar.gunun.item.Glock17Item;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;

public class Glock17Model extends GeoModel<Glock17Item> {
    private static final ResourceLocation MODEL =
            new ResourceLocation(Gunun.MOD_ID, "geckolib/models/item/glock_17.geo.json");
    private static final ResourceLocation TEXTURE =
            new ResourceLocation(Gunun.MOD_ID, "textures/item/glock_17.png");
    private static final ResourceLocation ANIMATION =
            new ResourceLocation(Gunun.MOD_ID, "geckolib/animations/item/glock_17.animation.json");

    @Override
    public ResourceLocation getModelResource(Glock17Item animatable) {
        return MODEL;
    }

    @Override
    public ResourceLocation getTextureResource(Glock17Item animatable) {
        return TEXTURE;
    }

    @Override
    public ResourceLocation getAnimationResource(Glock17Item animatable) {
        return ANIMATION;
    }
}
