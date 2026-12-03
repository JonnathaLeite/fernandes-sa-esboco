<?php
/**
 * Modelo padrão do WordPress: lista os artigos, como a página do blog.
 *
 * @package FernandesSa
 */

get_header();
?>
<main id="conteudo">
	{{ capa }}
	<section class="wrap section noticias" aria-label="Artigos">
		<?php if ( have_posts() ) : ?>
			<div class="post-grid">
				<?php
				while ( have_posts() ) :
					the_post();
					get_template_part( 'partes/cartao-artigo' );
				endwhile;
				?>
			</div>
			<?php the_posts_pagination( array( 'mid_size' => 1 ) ); ?>
		<?php else : ?>
			<p>Em breve, novos artigos.</p>
		<?php endif; ?>
	</section>
</main>
<?php
get_footer();
